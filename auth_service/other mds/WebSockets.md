# 🔌 WebSockets Complete Guide for MediQwik

## 📚 Table of Contents

1. [What are WebSockets?](#what-are-websockets)
2. [Why Use WebSockets?](#why-use-websockets)
3. [How WebSockets Work](#how-websockets-work)
4. [WebSockets in Your Project](#websockets-in-your-project)
5. [Implementation Details](#implementation-details)
6. [Real-World Actions](#real-world-actions)
7. [How to Test](#how-to-test)

---

## 1️⃣ What are WebSockets?

### Simple Analogy 🎯

Think of communication like this:

**Traditional HTTP (Request-Response):**

- Like sending letters via post office
- You: "Hey server, give me data" ✉️
- Server: "Here's your data" ✉️
- You: "Hey server, did anything change?" ✉️
- Server: "Nope" ✉️
- You: "How about now?" ✉️
- Server: "Still nope" ✉️
- **Problem:** You have to keep asking! 😫

**WebSockets (Persistent Connection):**

- Like having a phone call 📞
- You: "Hello server!"
- Server: "Hello! I'm connected"
- Server: "Hey! Something changed!" (sends automatically)
- Server: "Update! New data available!" (sends automatically)
- **Benefit:** Server can push data whenever needed! 🎉

### Technical Definition

WebSockets are a **bidirectional, full-duplex communication protocol** that provides a persistent connection between client (browser) and server.

- **Bidirectional**: Both client and server can send messages
- **Full-duplex**: Both can send messages simultaneously
- **Persistent**: Connection stays open until explicitly closed

---

## 2️⃣ Why Use WebSockets?

### Perfect For Real-Time Features:

✅ **Live Updates** - No page refresh needed  
✅ **Instant Notifications** - Server pushes data immediately  
✅ **Live Tracking** - Like GPS location updates  
✅ **Chat Applications** - Real-time messaging  
✅ **Live Dashboards** - Updating metrics in real-time  
✅ **Collaborative Editing** - Multiple users editing simultaneously

### Traditional HTTP vs WebSockets:

| Feature     | HTTP                      | WebSockets           |
| ----------- | ------------------------- | -------------------- |
| Connection  | New for each request      | Persistent           |
| Direction   | Client → Server only      | Both ways            |
| Overhead    | High (headers every time) | Low (once connected) |
| Latency     | Higher                    | Lower                |
| Real-time   | ❌ Needs polling          | ✅ Native            |
| Server Push | ❌ Not possible           | ✅ Yes               |

### In Your Healthcare App:

- 🚑 **Ambulance Tracking**: Real-time GPS updates
- 🏥 **Hospital Dashboard**: Live bed availability
- 🚨 **Emergency Requests**: Instant notifications
- 📊 **Capacity Updates**: Live statistics

---

## 3️⃣ How WebSockets Work

### The Handshake Process

```
1. CLIENT: Hey server, I want a WebSocket connection!
   GET /ws/hospital/1/ HTTP/1.1
   Upgrade: websocket
   Connection: Upgrade

2. SERVER: Sure! Let's upgrade this connection
   HTTP/1.1 101 Switching Protocols
   Upgrade: websocket
   Connection: Upgrade

3. 🎉 CONNECTION ESTABLISHED!
   (Now both can send messages freely)

4. CLIENT → SERVER: Message
   SERVER → CLIENT: Message
   (continues until closed)
```

### Lifecycle

```
┌─────────────┐
│   CONNECT   │ → Client initiates connection
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   ACCEPT    │ → Server accepts after validation
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ SEND/RECEIVE│ → Bidirectional messaging
│   (loop)    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ DISCONNECT  │ → Connection closes
└─────────────┘
```

---

## 4️⃣ WebSockets in Your Project

### Your Stack 🛠️

**Django Channels** - Extends Django to handle WebSockets

```
Django (HTTP) + Channels (WebSocket) = Full Real-Time App
```

### Architecture

```
┌──────────────────────────────────────────────────────────┐
│                       BROWSER                             │
│  JavaScript WebSocket Client                              │
└────────────────┬─────────────────────────────────────────┘
                 │
                 │ ws://example.com/ws/hospital/1/
                 │
                 ▼
┌──────────────────────────────────────────────────────────┐
│                     DJANGO SERVER                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │  ASGI Application (asgi.py)                      │   │
│  │  - Routes HTTP to Django                          │   │
│  │  - Routes WebSocket to Channels                   │   │
│  └────────────────┬─────────────────────────────────┘   │
│                   │                                       │
│  ┌────────────────▼─────────────────────────────────┐   │
│  │  URL Router (routing.py)                          │   │
│  │  - /ws/hospital/<id>/                             │   │
│  │  - /ws/ambulance/<link>/                          │   │
│  │  - /ws/emergency/<id>/                            │   │
│  └────────────────┬─────────────────────────────────┘   │
│                   │                                       │
│  ┌────────────────▼─────────────────────────────────┐   │
│  │  Consumer (consumers.py)                          │   │
│  │  - HospitalConsumer                               │   │
│  │  - AmbulanceConsumer                              │   │
│  │  - EmergencyRequestConsumer                       │   │
│  └────────────────┬─────────────────────────────────┘   │
│                   │                                       │
│  ┌────────────────▼─────────────────────────────────┐   │
│  │  Django Models (Database)                         │   │
│  │  - HospitalProfile                                │   │
│  │  - AmbulanceTracking                              │   │
│  │  - EmergencyRequest                               │   │
│  └───────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────┘
```

---

## 5️⃣ Implementation Details

### 1. Configure ASGI (asgi.py)

```python
# Your asgi.py file
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack

application = ProtocolTypeRouter({
    "http": django_asgi_app,       # Regular Django views
    "websocket": AuthMiddlewareStack(  # WebSocket connections
        URLRouter(websocket_urlpatterns)
    ),
})
```

**What this does:**

- Routes HTTP requests → Django
- Routes WebSocket requests → Channels
- Wraps WebSocket with authentication (so you know which user is connected)

---

### 2. Define Routes (routing.py)

```python
# Your routing.py file
websocket_urlpatterns = [
    path('ws/hospital/<int:hospital_id>/', consumers.HospitalConsumer.as_asgi()),
    path('ws/ambulance/<str:tracking_link>/', consumers.AmbulanceConsumer.as_asgi()),
    path('ws/emergency/<int:request_id>/', consumers.EmergencyRequestConsumer.as_asgi()),
]
```

**What this does:**

- Maps WebSocket URLs to consumers
- Like URL patterns in Django, but for WebSockets
- Extracts parameters from URL (hospital_id, tracking_link, etc.)

---

### 3. Create Consumers (consumers.py)

A **Consumer** is like a Django view, but for WebSockets.

#### Basic Consumer Structure:

```python
class HospitalConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        """Called when client connects"""
        # 1. Extract URL parameters
        self.hospital_id = self.scope['url_route']['kwargs']['hospital_id']

        # 2. Create a unique group name
        self.room_group_name = f'hospital_{self.hospital_id}'

        # 3. Join the group (for broadcasting)
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        # 4. Accept the connection
        await self.accept()

        # 5. Send initial data
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'data': {'message': 'Welcome!'}
        }))

    async def disconnect(self, close_code):
        """Called when client disconnects"""
        # Leave the group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        """Called when client sends a message"""
        data = json.loads(text_data)

        # Handle different message types
        if data['type'] == 'update_capacity':
            await self.handle_capacity_update(data)

    async def capacity_update(self, event):
        """Called when broadcasting to group"""
        # Send to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'capacity_update',
            'data': event['data']
        }))
```

---

## 6️⃣ Real-World Actions in Your App

### Action 1: Hospital Dashboard - Live Bed Updates 🏥

**Scenario:** Hospital staff updates bed availability

```
┌──────────────┐                 ┌──────────────┐
│  HOSPITAL 1  │                 │  HOSPITAL 2  │
│  Dashboard   │                 │  Dashboard   │
└──────┬───────┘                 └──────┬───────┘
       │                                │
       │ Connected to:                  │ Connected to:
       │ ws://...ws/hospital/1/         │ ws://...ws/hospital/2/
       │                                │
       ▼                                ▼
┌─────────────────────────────────────────────────┐
│          CHANNEL LAYER (Groups)                  │
│  ┌──────────────┐      ┌──────────────┐        │
│  │ hospital_1   │      │ hospital_2   │        │
│  │ [Client A]   │      │ [Client B]   │        │
│  └──────────────┘      └──────────────┘        │
└─────────────────────────────────────────────────┘
```

**Flow:**

1. Hospital staff opens dashboard
2. JavaScript creates WebSocket connection
3. Server sends initial data (beds, ICU, etc.)
4. Staff updates "Available Beds: 45"
5. Server saves to database
6. Server broadcasts to all connected clients
7. All dashboards update automatically!

**Code Example:**

```javascript
// Frontend JavaScript
const ws = new WebSocket("ws://localhost:8000/ws/hospital/1/");

// 1. Connection opened
ws.onopen = function (e) {
  console.log("Connected to hospital dashboard");
};

// 2. Receive messages
ws.onmessage = function (event) {
  const data = JSON.parse(event.data);

  if (data.type === "capacity_update") {
    // Update UI
    document.getElementById("available-beds").textContent =
      data.data.available_beds;
  }

  if (data.type === "emergency_request") {
    // Show notification
    showNotification("New emergency request!");
  }
};

// 3. Send message
function updateBeds(newCount) {
  ws.send(
    JSON.stringify({
      type: "update_capacity",
      available_beds: newCount,
    }),
  );
}
```

---

### Action 2: Ambulance Live Tracking 🚑

**Scenario:** Patient tracks ambulance in real-time

```
Patient Phone               Hospital System
     │                           │
     │ 1. Request emergency      │
     │ ─────────────────────────>│
     │                           │
     │ 2. Ambulance dispatched   │
     │<─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─│
     │                           │
     │ 3. Connect to WS          │
     │ ws://.../ambulance/ABC123/│
     │<──────────────────────────│
     │                           │
     │ 4. Location updates       │
     │<══════════════════════════│ Every 10 seconds
     │ (lat: 17.123, lng: 78.456)│
     │<══════════════════════════│
     │ (lat: 17.124, lng: 78.457)│
     │<══════════════════════════│
```

**What happens:**

1. Patient requests emergency help
2. Hospital assigns ambulance
3. Patient gets tracking link
4. Patient connects to WebSocket
5. Ambulance driver's phone/GPS sends location updates
6. Server broadcasts location to patient
7. Map updates in real-time!

---

### Action 3: Emergency Request Updates 🚨

**Scenario:** Real-time status updates for emergency requests

```python
# When hospital responds to emergency
def respond_to_emergency(request):
    emergency = EmergencyRequest.objects.get(id=123)
    emergency.status = 'accepted'
    emergency.save()

    # Broadcast to patient's WebSocket
    from channels.layers import get_channel_layer
    from asgiref.sync import async_to_sync

    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'emergency_request_{emergency.id}',
        {
            'type': 'request_status_update',
            'data': {
                'status': 'accepted',
                'hospital': emergency.hospital.hospital_name,
                'message': 'Help is on the way!',
                'eta': '15 minutes'
            }
        }
    )
```

**Patient sees:**

- ✅ Request received (instant)
- ✅ Hospital accepted (instant)
- ✅ Ambulance dispatched (instant)
- ✅ Estimated arrival time (instant)
- ✅ Ambulance arrived (instant)

**All without refreshing the page!**

---

## 7️⃣ How to Test

### Setup Requirements

1. **Install Dependencies:**

```bash
pip install channels
pip install channels-redis  # For production
pip install daphne  # ASGI server
```

2. **Run Server:**

```bash
# Development (use daphne for WebSockets)
daphne mediqwik.asgi:application -p 8000

# Or use Django's runserver (has basic WebSocket support)
python manage.py runserver
```

---

### Test with Browser Console

Open browser console (F12) and try:

```javascript
// 1. Connect to hospital WebSocket
const ws = new WebSocket("ws://localhost:8000/ws/hospital/1/");

// 2. Log connection
ws.onopen = () => console.log("✅ Connected!");

// 3. Log incoming messages
ws.onmessage = (event) => {
  console.log("📨 Received:", JSON.parse(event.data));
};

// 4. Send a message
ws.send(
  JSON.stringify({
    type: "update_capacity",
    available_beds: 45,
  }),
);

// 5. Close connection
ws.close();
```

---

### Test with Python

```python
# test_websockets.py
import asyncio
import websockets
import json

async def test_hospital_ws():
    uri = "ws://localhost:8000/ws/hospital/1/"

    async with websockets.connect(uri) as websocket:
        # Receive initial message
        response = await websocket.recv()
        print(f"Received: {response}")

        # Send update
        await websocket.send(json.dumps({
            "type": "update_capacity",
            "available_beds": 50
        }))

        # Receive confirmation
        response = await websocket.recv()
        print(f"Received: {response}")

# Run test
asyncio.run(test_hospital_ws())
```

---

## 🎓 Key Concepts Summary

| Concept           | Simple Explanation                                   |
| ----------------- | ---------------------------------------------------- |
| **Consumer**      | Like a Django view, but for WebSockets               |
| **Group**         | Collection of connected clients (for broadcasting)   |
| **Channel Layer** | Message bus for communication between consumers      |
| **async/await**   | Asynchronous programming (don't block)               |
| **ASGI**          | Async Server Gateway Interface (like WSGI but async) |

---

## 📊 Message Flow Diagram

```
1. CONNECT
   Browser ─────connect()────────> Consumer
   Browser <────accept()────────── Consumer
   Browser <────send(initial)───── Consumer

2. SEND MESSAGE
   Browser ─────send(data)───────> Consumer.receive()
                                    │
                                    ▼
                                Database Update
                                    │
                                    ▼
                              Broadcast to Group
                                    │
                                    ▼
   Browser1 <──────────────── capacity_update()
   Browser2 <──────────────── capacity_update()
   Browser3 <──────────────── capacity_update()

3. DISCONNECT
   Browser ─────close()──────────> Consumer.disconnect()
```

---

## 🚀 Your Implementation

You have **3 consumers** in your project:

### 1. **HospitalConsumer** (`ws/hospital/<id>/`)

- **Who uses:** Hospital staff
- **Purpose:** Real-time dashboard updates
- **Actions:**
  - Live bed availability
  - New emergency requests
  - Ambulance status changes
  - Ventilator updates

### 2. **AmbulanceConsumer** (`ws/ambulance/<tracking_link>/`)

- **Who uses:** Patients, family, hospital
- **Purpose:** Track ambulance in real-time
- **Actions:**
  - GPS location updates
  - Status changes (dispatched, en route, arrived)
  - ETA updates

### 3. **EmergencyRequestConsumer** (`ws/emergency/<request_id>/`)

- **Who uses** Patients who made emergency request
- **Purpose:** Track emergency request status
- **Actions:**
  - Request accepted/rejected
  - Ambulance assigned
  - Doctor assigned
  - Status updates

---

## 💡 Best Practices

1. **Authentication:** Always verify user has access
2. **Error Handling:** Catch exceptions gracefully
3. **Reconnection:** Handle disconnects with auto-reconnect
4. **Heartbeat:** Send ping/pong to keep connection alive
5. **Clean Code:** Use async properly
6. **Security:** Validate all incoming data

---

## 🐛 Common Issues

### Issue 1: Connection Fails

```
❌ WebSocket connection failed
```

**Solution:**

- Check if Daphne/ASGI server is running
- Verify URL is correct (ws:// not http://)
- Check authentication/permissions

### Issue 2: Messages Not Broadcasting

```
❌ Only sender receives update
```

**Solution:**

- Ensure using channel_layer.group_send()
- Check Redis is running (for production)
- Verify all clients are in the same group

### Issue 3: Database Errors

```
❌ SynchronousOnlyOperation
```

**Solution:**

- Use @database_sync_to_async decorator
- Don't call ORM directly in async functions

---

## 📚 Learning Resources

1. **Django Channels Docs:** https://channels.readthedocs.io/
2. **WebSocket MDN:** https://developer.mozilla.org/en-US/docs/Web/API/WebSocket
3. **Async Python:** https://docs.python.org/3/library/asyncio.html

---

## 🎯 Next Steps

1. ✅ Understand the basics (you're here!)
2. 📝 Read your consumers.py thoroughly
3. 🧪 Test in browser console
4. 🎨 Build frontend WebSocket clients
5. 🚀 Deploy with Redis for production

---

**Remember:** WebSockets are just persistent connections that allow real-time, bidirectional communication. Your project already has a great implementation for healthcare real-time features! 🏥✨
