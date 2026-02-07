def validate_code_input(data):
    """Validate code input for analysis/refactoring"""
    if not data:
        return "Request body is required"
    
    if 'code' not in data:
        return "Missing required field: code"
    
    if not data['code'] or not data['code'].strip():
        return "Code cannot be empty"
    
    if len(data['code']) > 100000:  # 100KB limit
        return "Code is too large (max 100KB)"
    
    return None

def validate_mission_request(data):
    """Validate learning mission request"""
    if not data:
        return "Request body is required"
    
    required_fields = ['code', 'issueType', 'currentStep', 'totalSteps']
    for field in required_fields:
        if field not in data:
            return f"Missing required field: {field}"
    
    if data['currentStep'] < 1 or data['currentStep'] > data['totalSteps']:
        return "Invalid step number"
    
    return None
