# Smart Parking Allocation & Zone Management System

## Project Overview
This project is an **in-memory smart parking system** designed for a city divided into zones. It simulates a real-world urban resource allocation system where vehicles request parking, slots are allocated based on availability and logic (zone preferences, first-available), and strict lifecycle states are enforced.

The system is implemented using **Python (Flask)** for the backend and **React** for the frontend, strictly adhering to custom data structure implementations (no built-in HashMaps for core logic) to strengthen understanding of fundamental DSA concepts.

## Objectives
- **Core DSA Concepts**: Implementation of arrays, linked lists, stacks, queues, and state machines without relying on high-level standard library containers for core logic.
- **System Design**: Modular architecture with separation of concerns (Managers, Models, Engines).
- **Resource Allocation**: Complex logic for slot allocation including cross-zone penalties and rollback mechanisms.
- **Analytics**: Real-time statistical analysis of system usage.

## Technical Stack
- **Backend**: Python (Flask)
- **Frontend**: React (Vite)
- **Data Structures**: Custom `DynamicArray` implementation used for core storage.
- **Persistence**: JSON-based file persistence (simulating database).

## File Structure & Requirement Mapping

The implementation maps the required C++ class structure to Python modules as follows:

| Requirement (C++) | Implementation (Python) | Description |
|-------------------|-------------------------|-------------|
| `Zone.h/cpp` | `models/zone.py` | Manages parking areas and slots within a zone. |
| `ParkingArea.h/cpp` | `models/parking_area.py` | Represents a specific parking area with slots. |
| `ParkingSlot.h/cpp` | `models/parking_slot.py` | Individual slot state management. |
| `Vehicle.h/cpp` | `models/vehicle.py` | Vehicle entity with preferences and type. |
| `ParkingRequest.h/cpp` | `models/parking_request.py` | Request lifecycle and state transitions. |
| `AllocationEngine.h/cpp` | `engines/allocation_engine.py` | Logic for finding and assigning slots. |
| `RollbackManager.h/cpp` | `managers/rollback_manager.py` | Handles cancellation and state restoration. |
| `ParkingSystem.h/cpp` | `services/parking_system.py` | Main facade coordinating all managers. |
| `main.cpp` | `app.py` | Entry point for the Flask application. |
| `*Manager` | `managers/` | Folder containing specific entity managers. |

## Core Functional Requirements Implemented

### 1. Zone-Based Representation
The city is divided into zones (e.g., Z1, Z2), each containing multiple parking areas. Zones have adjacency and preference logic integrated into the `ZoneManager`.

### 2. Request Lifecycle & State Machine
Every booking follows a strict state transition:
- `REQUESTED`: Initial state.
- `ALLOCATED`: Slot assigned.
- `OCCUPIED`: Vehicle parked.
- `RELEASED`: Session ended (Success).
- `CANCELLED`: Aborted at any point before release.

### 3. Allocation Logic
The `AllocationEngine` implements:
- **Same-Zone Preference**: Prioritizes the requested zone.
- **First-Available**: Linearly searches for free slots.
- **Cross-Zone Allocation**: If the preferred zone is full, allocates in nearby zones with a cost penalty.

### 4. Cancellation & Rollback
The `RollbackManager` ensures data integrity:
- If a request is cancelled, previous actions (slot reservation, state changes) are undone.
- Supports undoing the last `k` operations to restore system state.

### 5. Analytics
The `AnalyticsEngine` computes real-time statistics from `data/requests.json`:
- Average parking duration.
- Zone utilization rates.
- Cancellation vs. Completion ratios.
- Revenue analysis.

## Setup and Installation

### Prerequisites
- Python 3.8+
- Node.js & npm

### Backend Setup
1. Navigate to the root directory.
2. Create and activate a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   # Windows
   .\venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install flask flask-cors
   ```
   *(Note: The project emphasizes custom implementations, so minimal external libraries are used).*

### Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```

## Running the Application

1. **Start the Backend**:
   From the root directory:
   ```bash
   python app.py
   ```
   The API will run on `http://localhost:5000`.

2. **Start the Frontend**:
   From the `frontend` directory:
   ```bash
   npm run dev
   ```
   Access the UI at the URL provided (usually `http://localhost:5173`).

## Testing
The project includes a suite of tests to verify requirements:
```bash
# Run all tests
python -m pytest

# Run specific verification scripts
python verify_request_management.py
python verify_analytics.py
```

## Documentation
- `design.md`: Contains detailed design decisions and complexity analysis.
- `data/`: Contains JSON files for persistence (`zones.json`, `vehicles.json`, `requests.json`).

## Team
- **Status**: 2-Student Group Project
- **Role**: System Integration, Testing, Documentation
