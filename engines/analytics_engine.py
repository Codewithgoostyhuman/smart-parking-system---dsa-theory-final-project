# engines/analytics_engine.py
"""
Analytics Engine for Smart Parking System
Provides real-time statistical analysis and insights
"""

import time
from models.states import RequestState


class AnalyticsEngine:
    """
    Comprehensive analytics for parking system
    
    Features:
    - Average parking duration
    - Zone utilization rates
    - Completion statistics
    - Peak usage analysis
    - Revenue calculations
    """
    
    def __init__(self, history_manager, zone_manager):
        """
        Initialize analytics engine
        
        Args:
            history_manager: HistoryManager instance
            zone_manager: ZoneManager instance
        """
        self.history_manager = history_manager
        self.zone_manager = zone_manager
    
    def get_average_parking_duration(self):
        """
        Calculate average parking duration across all completed requests
        
        Returns:
            float: Average duration in seconds
        
        Time Complexity: O(n) where n = number of requests
        Space Complexity: O(1)
        """
        all_requests = self.history_manager.get_all_requests()
        
        total_duration = 0.0
        count = 0
        
        for request in all_requests:
            # Only count released (completed) requests
            if request.state == RequestState.RELEASED:
                duration = request.calculate_duration()
                if duration > 0:
                    total_duration += duration
                    count += 1
        
        if count == 0:
            return 0.0
        
        return total_duration / count
    
    def get_zone_utilization_rate(self, zone_id):
        """
        Calculate current utilization rate for a specific zone
        
        Args:
            zone_id: Zone identifier
        
        Returns:
            float: Utilization percentage (0-100)
        
        Time Complexity: O(n) where n = number of areas in zone
        Space Complexity: O(1)
        """
        zone = self.zone_manager.get_zone(zone_id)
        
        if not zone:
            raise ValueError(f"Zone {zone_id} not found")
        
        total_capacity = zone.get_total_capacity()
        
        if total_capacity == 0:
            return 0.0
        
        available_slots = zone.get_available_slots_count()
        occupied_slots = total_capacity - available_slots
        
        utilization_rate = (occupied_slots / total_capacity) * 100
        
        return round(utilization_rate, 2)
    
    def get_all_zones_utilization(self):
        """
        Get utilization rates for all zones
        
        Returns:
            list: List of dicts with zone_id and utilization_rate
        
        Time Complexity: O(z * n) where z = zones, n = areas per zone
        Space Complexity: O(z)
        """
        all_zones = self.zone_manager.get_all_zones()
        utilization_data = []
        
        for zone in all_zones:
            rate = self.get_zone_utilization_rate(zone.zone_id)
            
            utilization_data.append({
                'zone_id': zone.zone_id,
                'zone_name': zone.zone_name,
                'utilization_rate': rate,
                'total_capacity': zone.get_total_capacity(),
                'available_slots': zone.get_available_slots_count()
            })
        
        return utilization_data
    
    def get_cancelled_vs_completed_ratio(self):
        """
        Calculate ratio of cancelled to completed requests
        
        Returns:
            dict: Statistics with counts and ratio
        
        Time Complexity: O(n) where n = number of requests
        Space Complexity: O(1)
        """
        all_requests = self.history_manager.get_all_requests()
        
        cancelled_count = 0
        completed_count = 0
        
        for request in all_requests:
            if request.state == RequestState.CANCELLED:
                cancelled_count += 1
            elif request.state == RequestState.RELEASED:
                completed_count += 1
        
        total = cancelled_count + completed_count
        
        if total == 0:
            ratio = 0.0
        else:
            ratio = cancelled_count / total
        
        return {
            'cancelled': cancelled_count,
            'completed': completed_count,
            'total': total,
            'cancellation_ratio': round(ratio, 4),
            'completion_ratio': round(1 - ratio, 4) if total > 0 else 0.0
        }
    
    def get_peak_usage_zones(self, top_n=5):
        """
        Identify zones with highest utilization
        
        Args:
            top_n: Number of top zones to return
        
        Returns:
            list: Top N zones sorted by utilization (descending)
        
        Time Complexity: O(z * n + z²) where z = zones, n = areas
        Space Complexity: O(z)
        """
        utilization_data = self.get_all_zones_utilization()
        
        # Sort using bubble sort (DSA requirement - no built-in sort)
        self._bubble_sort_by_utilization(utilization_data)
        
        # Return top N
        result = []
        limit = min(top_n, len(utilization_data))
        
        for i in range(limit):
            result.append(utilization_data[i])
        
        return result
    
    def get_cross_zone_allocation_stats(self):
        """
        Calculate statistics for cross-zone allocations
        
        Returns:
            dict: Cross-zone allocation statistics
        
        Time Complexity: O(n) where n = number of requests
        Space Complexity: O(1)
        """
        all_requests = self.history_manager.get_all_requests()
        
        total_allocations = 0
        cross_zone_allocations = 0
        same_zone_allocations = 0
        
        for request in all_requests:
            if request.state in [RequestState.ALLOCATED, RequestState.OCCUPIED, RequestState.RELEASED]:
                total_allocations += 1
                
                if request.is_cross_zone:
                    cross_zone_allocations += 1
                else:
                    same_zone_allocations += 1
        
        if total_allocations == 0:
            cross_zone_rate = 0.0
        else:
            cross_zone_rate = cross_zone_allocations / total_allocations
        
        return {
            'total_allocations': total_allocations,
            'same_zone': same_zone_allocations,
            'cross_zone': cross_zone_allocations,
            'cross_zone_rate': round(cross_zone_rate, 4)
        }
    
    def get_revenue_statistics(self):
        """
        Calculate total revenue and statistics
        
        Returns:
            dict: Revenue statistics
        
        Time Complexity: O(n) where n = number of requests
        Space Complexity: O(1)
        """
        all_requests = self.history_manager.get_all_requests()
        
        total_revenue = 0.0
        completed_count = 0
        
        for request in all_requests:
            if request.state == RequestState.RELEASED:
                total_revenue += request.total_cost
                completed_count += 1
        
        if completed_count == 0:
            average_revenue = 0.0
        else:
            average_revenue = total_revenue / completed_count
        
        return {
            'total_revenue': round(total_revenue, 2),
            'completed_transactions': completed_count,
            'average_revenue_per_transaction': round(average_revenue, 2)
        }
    
    def get_hourly_usage_distribution(self):
        """
        Get distribution of parking requests by hour (last 24 hours)
        
        Returns:
            dict: Hour-wise request distribution
        
        Time Complexity: O(n) where n = number of requests
        Space Complexity: O(24) = O(1)
        """
        # Initialize 24-hour buckets
        hourly_distribution = {}
        for hour in range(24):
            hourly_distribution[hour] = 0
        
        all_requests = self.history_manager.get_all_requests()
        current_time = time.time()
        twenty_four_hours_ago = current_time - (24 * 3600)
        
        for request in all_requests:
            if request.request_time >= twenty_four_hours_ago:
                # Convert timestamp to hour (0-23)
                request_hour = time.localtime(request.request_time).tm_hour
                hourly_distribution[request_hour] += 1
        
        return hourly_distribution
    
    def get_vehicle_parking_history(self, vehicle_id):
        """
        Get complete parking history for a specific vehicle
        
        Args:
            vehicle_id: Vehicle identifier
        
        Returns:
            dict: Vehicle's parking history and statistics
        
        Time Complexity: O(n) where n = number of requests
        Space Complexity: O(m) where m = requests by this vehicle
        """
        all_requests = self.history_manager.get_all_requests()
        
        vehicle_requests = []
        total_cost = 0.0
        total_duration = 0.0
        completed_trips = 0
        
        for request in all_requests:
            if request.vehicle_id == vehicle_id:
                vehicle_requests.append(request.to_dict())
                
                if request.state == RequestState.RELEASED:
                    total_cost += request.total_cost
                    total_duration += request.calculate_duration()
                    completed_trips += 1
        
        if completed_trips == 0:
            avg_duration = 0.0
            avg_cost = 0.0
        else:
            avg_duration = total_duration / completed_trips
            avg_cost = total_cost / completed_trips
        
        return {
            'vehicle_id': vehicle_id,
            'total_trips': len(vehicle_requests),
            'completed_trips': completed_trips,
            'total_cost': round(total_cost, 2),
            'total_duration_hours': round(total_duration / 3600, 2),
            'average_duration_hours': round(avg_duration / 3600, 2),
            'average_cost': round(avg_cost, 2),
            'history': vehicle_requests
        }
    
    def get_system_health_metrics(self):
        """
        Get overall system health and performance metrics
        
        Returns:
            dict: System health indicators
        
        Time Complexity: O(z * n) where z = zones, n = areas
        Space Complexity: O(1)
        """
        all_zones = self.zone_manager.get_all_zones()
        
        total_capacity = 0
        total_available = 0
        
        for zone in all_zones:
            total_capacity += zone.get_total_capacity()
            total_available += zone.get_available_slots_count()
        
        if total_capacity == 0:
            overall_utilization = 0.0
        else:
            overall_utilization = ((total_capacity - total_available) / total_capacity) * 100
        
        all_requests = self.history_manager.get_all_requests()
        active_requests = 0
        
        for request in all_requests:
            if request.state in [RequestState.ALLOCATED, RequestState.OCCUPIED]:
                active_requests += 1
        
        return {
            'total_capacity': total_capacity,
            'available_slots': total_available,
            'occupied_slots': total_capacity - total_available,
            'overall_utilization': round(overall_utilization, 2),
            'active_requests': active_requests,
            'total_zones': len(all_zones),
            'timestamp': time.time()
        }
    
    def _bubble_sort_by_utilization(self, zones_data):
        """
        Bubble sort implementation for sorting zones by utilization
        Sorts in descending order (highest utilization first)
        
        Args:
            zones_data: List of zone utilization dictionaries
        
        Time Complexity: O(n²) where n = number of zones
        Space Complexity: O(1)
        """
        n = len(zones_data)
        
        for i in range(n):
            swapped = False
            
            for j in range(0, n - i - 1):
                # Sort in descending order
                if zones_data[j]['utilization_rate'] < zones_data[j + 1]['utilization_rate']:
                    # Swap
                    zones_data[j], zones_data[j + 1] = zones_data[j + 1], zones_data[j]
                    swapped = True
            
            # If no swaps occurred, array is sorted
            if not swapped:
                break