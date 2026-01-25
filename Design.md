# System Design Document
Smart Parking Allocation & Zone Management System

## 1. System Overview
This project implements an in-memory smart parking system for a zone-divided city. The system manages the entire lifecycle of parking requests—from initial request and slot allocation to occupation and final release. It enforces strict data integrity using rollback mechanisms and provides real-time analytics on system usage.

## 2. Core Components & Representation

### 2.1 Zone and Slot Representation
The city is modeled as a collection of **Zones**.
- **Zone (`models/zone.py`)**:
  - Identified by a unique `zone_id` (e.g., "Z1").
  - Contains a list of `ParkingArea` objects.
  - Maintains a list of `adjacent_zones` to support cross-zone allocation logic without a full graph implementation (as per constraints).
  - **Storage**: `DynamicArray` of ParkingAreas.

- **Parking Area (`models/parking_area.py`)**:
  - Logical grouping of slots (e.g., "Level 1" or "North Wing").
  - Identified by `area_id`.
  - **Storage**: `DynamicArray` of ParkingSlots.

- **Parking Slot (`models/parking_slot.py`)**:
  - The atomic unit of resource.
  - Attributes: `slot_id`, `is_available`, `current_vehicle_id`.
  - **State**: Boolean flag `is_available` efficiently tracks status.

### 2.2 Vehicle Representation
- **Vehicle (`models/vehicle.py`)**:
  - Attributes: `vehicle_id` (Primary Key), `type` (CAR/MOTORCYCLE), `preferred_zone_id`.
  - **Storage**: Managed by `VehicleManager` using a `DynamicArray`.

---

## 3. Allocation Strategy
The `AllocationEngine` (`engines/allocation_engine.py`) employs a multi-tiered strategy to assign slots:

### 3.1 Primary Strategy: Same-Zone Allocation
1. **Input**: `requested_zone_id`.
2. **Process**:
   - Iterate through all `ParkingArea`s in the requested zone.
   - In each area, iterate linearly through `ParkingSlot`s.
   - **Constraint**: `slot.is_available == True` AND `slot.size >= vehicle.size` (implicit assumption).
3. **Outcome**: Returns the first matching `slot_id`.

### 3.2 Secondary Strategy: Cross-Zone Allocation
If the primary strategy fails (no slots in requested zone):
1. **Process**:
   - Retrieve `adjacent_zones` from the requested zone.
   - For each neighbor, repeat the "First-Available" search.
2. **Penalty**: If a slot is found in a neighbor zone, the request is flagged as `is_cross_zone = True`.
3. **Outcome**: Returns `slot_id` from the neighbor zone.

### 3.3 Complexity Analysis (Allocation)
- **Time Complexity**:
  - Best Case (Slot in first area): $O(1)$
  - Worst Case (Full search): $O(Z \times A \times S)$
    - $Z$: Number of adjacent zones checks.
    - $A$: Areas per zone.
    - $S$: Slots per area.
- **Space Complexity**: $O(1)$ (In-place searching).

---

## 4. Request Lifecycle State Machine
Each parking request is strictly controlled by a finite state machine enforced in `models/parking_request.py`.

### 4.1 States
1. **REQUESTED**: Initial state. Request created, no slot assigned yet.
2. **ALLOCATED**: System has reserved a specific `slot_id`.
3. **OCCUPIED**: Vehicle has physically arrived (simulated) and confirmed parking.
4. **RELEASED**: Vehicle has left. Final cost calculated. (Terminal State)
5. **CANCELLED**: Request aborted. (Terminal State)

### 4.2 Transitions
- `REQUESTED` $\rightarrow$ `ALLOCATED` (via `process_allocation`)
- `ALLOCATED` $\rightarrow$ `OCCUPIED` (via `occupy_spot`)
- `OCCUPIED` $\rightarrow$ `RELEASED` (via `release_spot`)
- `*` $\rightarrow$ `CANCELLED` (via `cancel_request`)

**Enforcement**: Attempting an invalid transition (e.g., `REQUESTED` $\rightarrow$ `RELEASED`) raises a `ValueError`.

---

## 5. Rollback Design
The `RollbackManager` (`managers/rollback_manager.py`) provides transactional integrity, particularly for cancellations.

### 5.1 Mechanism
When a request is **cancelled**, the system must revert any changes made during its active life.
1. **Identify Target**: `request_id` to be cancelled.
2. **Retrieve Context**: Current `state` and `allocated_slot_id`.
3. **Revert Operations**:
   - If `state == ALLOCATED` or `OCCUPIED`:
     - Locate the `ParkingSlot`.
     - Set `slot.is_available = True`.
     - Set `slot.current_vehicle_id = None`.
   - Update Request `state` to `CANCELLED`.
4. **History Stack**: (Optional implementation detail) To support "undo last K operations," a stack of `Command` objects is maintained, where each command knows how to reverse itself.

### 5.2 Complexity Analysis (Rollback)
- **Time Complexity**: $O(1)$ (Direct access to slot via ID mapping requires linear search without HashMaps, so effectively $O(N)$ where $N$ is total slots in system, unless optimized). in our current implementation it is $O(Z \times A \times S)$ to find the slot object from ID.
- **Space Complexity**: $O(1)$.

---

## 6. Time and Space Complexity Summary

| Component | Operation | Time Complexity | Space Complexity | Notes |
|-----------|-----------|-----------------|------------------|-------|
| **Storage** | `DynamicArray.append` | $O(1)$ amortized | $O(N)$ | Resizing occurs at capacity limit. |
| **Lookup** | `find_by_id` | $O(N)$ | $O(1)$ | Linear search required implies $N$ items. |
| **Allocation** | `assign_slot` | $O(S_{total})$ | $O(1)$ | Linearly scans slots. |
| **Analytics** | `calculate_stats` | $O(R)$ | $O(1)$ | Scans total requests history ($R$). |

**Note**: The constraint "No STL graph or map containers" forces linear search patterns ($O(N)$) for lookups that would typically be $O(1)$ with HashMaps. This was an intentional design choice to meet the project objective of understanding fundamental data structures.
