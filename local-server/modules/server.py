# from modules.memory import event_log
# from modules.settings import get_config
# from http.server import BaseHTTPRequestHandler, HTTPServer
# import json
# import threading
# from rich import print, print_json

# process_ai_reaction_callback = None

# def set_ai_event_callback(callback):
#     global process_ai_reaction_callback
#     process_ai_reaction_callback = callback

# class Handler(BaseHTTPRequestHandler):
#     def do_POST(self):
#         if self.path != "/event":
#             self.send_error(404)
#             return

#         content_length = int(self.headers.get("Content-Length", 0))
#         body = self.rfile.read(content_length)

#         try:
#             data = json.loads(body)

#         except json.JSONDecodeError:
#             self.send_response(400)
#             self.send_header("Content-Type", "application/json")
#             self.end_headers()

#             response = {
#                 "error": "No JSON data received"
#             }

#             self.wfile.write(json.dumps(response).encode())
#             return

#         print("[EVENT]: " + str(data))

#         event_log.append(data)

#         threading.Thread(
#             target=process_ai_reaction_callback,
#             args=(data,),
#             daemon=True
#         ).start()

#         response = {
#             "status": "received"
#         }

#         self.send_response(200)
#         self.send_header("Content-Type", "application/json")
#         self.end_headers()

#         self.wfile.write(json.dumps(response).encode())


# def run_http_server():
#     print(f"[orange1][HTTP] Starting AI HTTP server on port {get_config().port}...[/orange1]")

#     server = HTTPServer(("127.0.0.1", get_config().port), Handler)

#     server.serve_forever()


import asyncio
import time
import uuid
import websockets
import json
from rich import print

from modules.settings import get_config
from modules.memory import event_log

clients = set()

process_ai_reaction_callback = None

def set_ai_event_callback(callback):
    global process_ai_reaction_callback
    process_ai_reaction_callback = callback

async def sendMessage(data: dict):
    """Broadcast to all connected clients"""
    if not clients:
        return
    
    data = data.copy()
    data["timestamp"] = time.time()
    data["id"] = str(uuid.uuid4())

    message = json.dumps(data)
    dead = set()

    for ws in clients:
        try:
            await ws.send(message)
        except Exception:
            dead.add(ws)

    for ws in dead:
        clients.discard(ws)

def onMessage(data: dict):
    """Internal message handler"""
    eventType = data.get("event", None)
    payload = data.get("payload", None)
    if not payload or not eventType:
        print(f"[orange1][WEBSOCKET] Bad data received[/orange1]")
        return
    
    print(f"[EVENT] Incoming event: {eventType}")
    
    event_log.append(data)
    
    if process_ai_reaction_callback:
        process_ai_reaction_callback(data)
    

async def handler(websocket):
    clients.add(websocket)
    print("[orange1][WEBSOCKET] Client connected[/orange1]")
    
    try:        
        async for message in websocket:
            try:
                data = json.loads(message)
            except json.JSONDecodeError:
                await websocket.send(json.dumps({
                    "error": "invalid json"
                }))
                continue
            
            # print(f"MESSAGE: {data}")
            
            onMessage(data)
    except Exception as ex:
        import traceback
        traceback.print_exc()
        print(f"[red][WEBSOCKET] Client caused error: {ex}[/red]")
        clients.discard(websocket)        
    except websockets.exceptions.ConnectionClosedError as ex:
        print("[red][WEBSOCKET] Client force disconnected[/red]")
        clients.discard(websocket)
    finally:
        print("[orange1][WEBSOCKET] Client disconnected[/orange1]")
        clients.discard(websocket)

async def run():
    async with websockets.serve(handler, "localhost", get_config().port):
        await asyncio.Future()  # run forever

def run_websocket_server():
    print(f"[orange1][WEBSOCKET] Starting AI Websocket Server on ws://localhost:{get_config().port}[/orange1]")
    asyncio.run(run())