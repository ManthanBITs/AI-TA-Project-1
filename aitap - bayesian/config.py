CONFIG = {
    'grid_size': 8,
    'max_lives': 2,
    
    'cost_walk': 2,
    'cost_jump': 3,
    
    'sensor_specs': {
        'thermal': {
            'Lava':  0.85,
            'Safe':  0.05,
            'Water': 0.01,
            'Wall':  0.05
        },
        'seismic': {
            'Lava':  0.60,
            'Safe':  0.05,
            'Water': 0.85,
            'Wall':  0.05
        }
    },
    
    'prior_magma': 0.4,
    'prior_aquifer': 0.4,
    'penalty_death': 5000,
    'max_scans_per_tile': 4,
    'risk_tolerance': 0.10,
    'wall_block_threshold': 0.9,
    
    'anim_speed': 150,
    'colors': {
        'lava': '#e74c3c',
        'water': '#3498db',
        'safe': '#2ecc71',
        'unknown': '#bdc3c7'
    }
}