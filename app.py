import os
import sys
import threading
from flask import Flask, jsonify
from flask_cors import CORS
from config import get_config
from services.parking_system import ParkingSystem

# Import blueprints
from routes.auth_routes import auth_bp
from routes.parking_routes import parking_bp
from routes.vehicle_routes import vehicle_bp
from routes.analytics_routes import analytics_bp
from routes.admin_routes import admin_bp


def create_app(config_name=None):
    """
    Application factory pattern
    
    Args:
        config_name: Configuration environment (development, production, testing)
    
    Returns:
        Flask: Configured Flask application
    """
    app = Flask(__name__)
    
    # Load configuration
    if config_name is None:
        import os
        config_name = os.getenv('FLASK_ENV', 'development')
    
    app.config.from_object(get_config(config_name))
    
    # Enable CORS
    CORS(app, origins=app.config.get('CORS_ORIGINS', '*'))
    
    # Initialize parking system
    parking_system = ParkingSystem()
    app.config['PARKING_SYSTEM'] = parking_system
    
    # Thread-safe lock for concurrent requests
    app.config['PARKING_LOCK'] = threading.Lock()
    
    # Initialize persistence
    from persistence import FileManager, AutoSaveManager
    file_manager = FileManager()
    app.config['FILE_MANAGER'] = file_manager
    
    # Try to load existing state
    print("Loading system state...")
    loaded = file_manager.load_state(parking_system)
    
    # Safe save flag - default to True, disable if load fails to prevent overwrite
    app.config['SAFE_TO_SAVE'] = True
    
    if loaded:
        print("System state loaded successfully.")
    else:
        # State load failed. Check if data files exist.
        
        data_exists = os.path.exists('data/zones.json') or os.path.exists('data/requests.json')
        
        if data_exists:
            print("WARNING: Failed to load existing system state, but data files exist.")
            print("Skipping default initialization to PREVENT DATA LOSS.")
            print("Disabling auto-save and shutdown save.")
            app.config['SAFE_TO_SAVE'] = False
        else:
            print("No existing state found. Initializing defaults...")
            initialize_system(parking_system)
            # Save immediate state
            file_manager.save_state(parking_system)
    
    # Setup auto-save (every 5 minutes)
    def check_safe_save():
        return app.config.get('SAFE_TO_SAVE', True)
        
    auto_save = AutoSaveManager(parking_system, file_manager, interval=300)
    # Monkey-patch save method to check safety flag
    original_save_loop = auto_save._auto_save_loop
    def safe_auto_save_loop():
        if check_safe_save():
            original_save_loop()
        else:
            print("Auto-save skipped (SAFE_TO_SAVE=False)")
    
    # We can't easily monkey-patch the loop since it's inside the thread target
    # Instead, we'll subclass or just modify how we call it?
    # Simpler: Pass the check function to AutoSaveManager if we could, but we can't change signature easily now.
    # Hack: We'll check inside cleanup. For auto-save, we can't easily stop it without changing the class.
    # Actually, we can just NOT start it if unsafe.
    
    if app.config['SAFE_TO_SAVE']:
        auto_save.start()
    app.config['AUTO_SAVE'] = auto_save
    
    # Register shutdown handler using atexit
    import atexit
    def cleanup():
        # Prevent parent process from overwriting child process's work in debug mode
        is_debug = os.getenv('FLASK_DEBUG', 'true').lower() == 'true'
        is_worker = os.getenv('WERKZEUG_RUN_MAIN') == 'true'
        
        if is_debug and not is_worker:
            return

        print("Shutting down... Saving state.")
        # Stop auto-save thread without saving from there. 
        # We will handle the manual save next, subject to safety checks.
        auto_save.stop(save_on_stop=False)
        
        if not app.config.get('SAFE_TO_SAVE', True):
            print("SKIPPING SAVE: System state was not loaded correctly.")
            return

        try:
            # Explicit manual save with is_shutdown=True
            file_manager.save_state(parking_system, is_shutdown=True)
            print("State saved.")
        except OSError as e:
            if getattr(e, 'winerror', 0) == 10038:
                pass # Ignore socket error on shutdown
            else:
                print(f"Error saving state: {e}")
        except Exception as e:
            print(f"Error saving state: {e}")
    
    atexit.register(cleanup)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(parking_bp)
    app.register_blueprint(vehicle_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(admin_bp)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register health check
    @app.route('/', methods=['GET'])
    def index():
        return jsonify({
            'app': app.config.get('APP_NAME'),
            'version': app.config.get('VERSION'),
            'status': 'running',
            'environment': app.config.get('ENV')
        }), 200
    
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({
            'status': 'healthy',
            'service': app.config.get('APP_NAME'),
            'version': app.config.get('VERSION')
        }), 200
    
    return app


def initialize_system(parking_system):
    """
    Initialize parking system with default zones and areas
    
    Args:
        parking_system: ParkingSystem instance
    """
    # Zone 1: Downtown
    parking_system.add_zone('Z1', 'Downtown', pricing_multiplier=2.0)
    parking_system.add_parking_area('Z1', 'A1', capacity=50)
    parking_system.add_parking_area('Z1', 'A2', capacity=30)
    
    # Zone 2: Airport
    parking_system.add_zone('Z2', 'Airport', pricing_multiplier=3.0)
    parking_system.add_parking_area('Z2', 'A1', capacity=100)
    parking_system.add_parking_area('Z2', 'A2', capacity=50)
    
    # Zone 3: Residential
    parking_system.add_zone('Z3', 'Residential', pricing_multiplier=1.0)
    parking_system.add_parking_area('Z3', 'A1', capacity=40)
    parking_system.add_parking_area('Z3', 'A2', capacity=25)
    
    # Zone 4: Shopping Mall
    parking_system.add_zone('Z4', 'Shopping Mall', pricing_multiplier=1.5)
    parking_system.add_parking_area('Z4', 'A1', capacity=80)
    
    # Set zone adjacency
    parking_system.set_zone_adjacency('Z1', ['Z2', 'Z3', 'Z4'])
    parking_system.set_zone_adjacency('Z2', ['Z1'])
    parking_system.set_zone_adjacency('Z3', ['Z1', 'Z4'])
    parking_system.set_zone_adjacency('Z4', ['Z1', 'Z3'])
    
    # Register sample vehicles
    parking_system.register_vehicle('VH001', 'John Doe', 'CAR', 'Z1')
    parking_system.register_vehicle('VH002', 'Jane Smith', 'CAR', 'Z2')
    parking_system.register_vehicle('VH003', 'Bob Johnson', 'BIKE', 'Z3')
    parking_system.register_vehicle('VH004', 'Alice Williams', 'CAR', 'Z1')
    parking_system.register_vehicle('VH005', 'Charlie Brown', 'TRUCK', 'Z4')


def register_error_handlers(app):
    """
    Register global error handlers
    
    Args:
        app: Flask application instance
    """
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'success': False,
            'error': 'Bad Request',
            'message': str(error)
        }), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'success': False,
            'error': 'Unauthorized',
            'message': 'Authentication required'
        }), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'success': False,
            'error': 'Forbidden',
            'message': 'Insufficient permissions'
        }), 403
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'success': False,
            'error': 'Not Found',
            'message': 'Resource not found'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'success': False,
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred'
        }), 500


# Create app instance
app = create_app()


if __name__ == '__main__':
    # Run development server
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'true').lower() == 'true'
    
    # Suppress annoying WinError 10038 on Windows shutdown
    import threading
    def custom_excepthook(args):
        if args.exc_type == OSError and args.exc_value.winerror == 10038:
            return  # Ignore this specific error
        sys.__excepthook__(args.exc_type, args.exc_value, args.exc_traceback)
    
    if hasattr(threading, 'excepthook'):
        threading.excepthook = custom_excepthook
    
    print(f"""
    ╔══════════════════════════════════════════════╗
    ║   Smart Parking System API Server           ║
    ║   Version: 1.0.0                             ║
    ║   Environment: {os.getenv('FLASK_ENV', 'development'): <28} ║
    ║   Port: {port: <37} ║
    ╚══════════════════════════════════════════════╝
    
    📍 API Base URL: http://localhost:{port}/api/v1
    📊 Health Check: http://localhost:{port}/health
    📚 Default Users:
       - driver1 / pass123 (Driver)
       - operator1 / pass123 (Operator)
       - admin1 / admin123 (Admin)
    
    🚀 Server starting...
    """)
    
    try:
        app.run(host='0.0.0.0', port=port, debug=debug)
    except OSError as e:
        if getattr(e, 'winerror', 0) != 10038:
            raise