# config.py

CONFIG = {
    # Costs
    'time_walk': 2,
    'time_jump': 3,
    'turn_cost': 1,
    
    # Penalties (The "Survival" Logic)
    'damage_penalty': 5000, 
    
    # Visualization
    'anim_speed': 3000, # ms per frame
    'colors': {
        'L': 'black',    
        'V': '#D32F2F',  
        'W': '#1976D2',  
        'B': '#9E9E9E'   
    },
    
    # Explanation (Gemini)
    'explain_enabled': True,
    'gemini_model': 'gemini-2.5-flash',  # Updated from legacy 'gemini-pro'
    'gemini_api_key': None,              # Keep None, use environment variables
    'explain_timeout': 30,
}