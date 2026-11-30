#!/usr/bin/env python3
"""WebSocket server that broadcasts each message to every client."""
import asyncio

import websockets
from websockets.exceptions import ConnectionClosed

connected_clients = set()


async def send_safe(client, message):
    """Send message to one client, ignoring it if it already left."""
    try:
        await client.send(message)
    except ConnectionClosed:
        pass


async def broadcast(message):
    """Send message to all currently connected clients."""
    clients = list(connected_clients)
    await asyncio.gather(*(send_safe(client, message) for client in clients))


async def connection_handler(websocket):
    """Track the client and broadcast B:<message> for each message."""
    connected_clients.add(websocket)
    try:
        async for message in websocket:
            await broadcast(f"B:{message}")
    except ConnectionClosed:
        pass
    finally:
        connected_clients.remove(websocket)


async def main():
    """Start the server and keep it running."""
    async with websockets.serve(connection_handler, "127.0.0.1", 8765):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
