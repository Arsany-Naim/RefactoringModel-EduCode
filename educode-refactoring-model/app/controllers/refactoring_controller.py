from flask import Blueprint, request, jsonify
from app.services.gemini_service import GeminiService
from app.services.code_generator_service import CodeGeneratorService, CODE_SMELL_DESCRIPTIONS
from app.utils.validators import validate_code_input, validate_mission_request
import traceback

refactoring_bp = Blueprint('refactoring', __name__, url_prefix='/api/refactoring')
gemini_service = GeminiService()
code_generator = CodeGeneratorService()

@refactoring_bp.route('/analyze', methods=['POST'])
def analyze_code():
    """
    Endpoint: POST /api/refactoring/analyze
    
    Analyzes code and returns structure with code smells
    
    Request Body:
    {
        "code": "public class MyClass { ... }",
        "language": "java"
    }
    """
    try:
        data = request.get_json()
        
        # Validate input
        validation_error = validate_code_input(data)
        if validation_error:
            return jsonify({"error": validation_error}), 400
        
        code = data.get('code')
        language = data.get('language', 'java')
        
        # Analyze code
        result = gemini_service.analyze_code_structure(code, language)
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500

@refactoring_bp.route('/refactor', methods=['POST'])
def refactor_code():
    """
    Endpoint: POST /api/refactoring/refactor
    
    Complete refactoring of code - returns full EduCode JSON structure
    
    Request Body:
    {
        "code": "public class MyClass { ... }",
        "language": "java"
    }
    """
    try:
        data = request.get_json()
        
        # Validate input
        validation_error = validate_code_input(data)
        if validation_error:
            return jsonify({"error": validation_error}), 400
        
        code = data.get('code')
        language = data.get('language', 'java')
        
        # Refactor code
        result = gemini_service.refactor_code_complete(code, language)
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500

@refactoring_bp.route('/hint', methods=['POST'])
def get_hint():
    """
    Endpoint: POST /api/refactoring/hint
    
    Get adaptive learning hint for current step
    
    Request Body:
    {
        "code": "public void longMethod() { ... }",
        "issueType": "LongMethod",
        "currentStep": 1,
        "totalSteps": 5,
        "language": "java"
    }
    """
    try:
        data = request.get_json()
        
        # Validate input
        validation_error = validate_mission_request(data)
        if validation_error:
            return jsonify({"error": validation_error}), 400
        
        # Get hint
        result = gemini_service.get_refactoring_hint(
            code=data.get('code'),
            issue_type=data.get('issueType'),
            current_step=data.get('currentStep'),
            total_steps=data.get('totalSteps'),
            language=data.get('language', 'java')
        )
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500

@refactoring_bp.route('/validate', methods=['POST'])
def validate_refactoring():
    """
    Endpoint: POST /api/refactoring/validate
    
    Validate student's refactoring attempt
    
    Request Body:
    {
        "originalCode": "...",
        "refactoredCode": "...",
        "expectedImprovement": "Extract method",
        "language": "java"
    }
    """
    try:
        data = request.get_json()
        
        # Validate input
        required_fields = ['originalCode', 'refactoredCode', 'expectedImprovement']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Validate refactoring
        result = gemini_service.validate_refactoring(
            original_code=data.get('originalCode'),
            refactored_code=data.get('refactoredCode'),
            expected_improvement=data.get('expectedImprovement'),
            language=data.get('language', 'java')
        )
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500

@refactoring_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "EduCode Refactoring Model",
        "version": "1.0.0"
    }), 200

# ========== CODE GENERATION ENDPOINTS ==========

@refactoring_bp.route('/generate', methods=['POST'])
def generate_code_example():
    """
    Endpoint: POST /api/refactoring/generate
    
    Generate code example with specific code smell for learning
    
    Request Body:
    {
        "smellType": "LongMethod",
        "difficulty": "medium",
        "theme": "animals",
        "language": "java"
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if 'smellType' not in data:
            return jsonify({"error": "Missing required field: smellType"}), 400
        
        smell_type = data.get('smellType')
        difficulty = data.get('difficulty', 'medium')
        theme = data.get('theme')  # Optional - will be random if not provided
        language = data.get('language', 'java')
        
        # Validate smell type
        valid_smells = list(CODE_SMELL_DESCRIPTIONS.keys())
        if smell_type not in valid_smells:
            return jsonify({
                "error": f"Invalid smell type. Valid types: {', '.join(valid_smells)}"
            }), 400
        
        # Generate code example
        result = code_generator.generate_code_example(smell_type, difficulty, theme, language)
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500

@refactoring_bp.route('/generate/mission', methods=['POST'])
def generate_mission():
    """
    Endpoint: POST /api/refactoring/generate/mission
    
    Generate complete learning mission with progressive steps
    
    Request Body:
    {
        "smellType": "LongMethod",
        "difficulty": "medium",
        "language": "java"
    }
    """
    try:
        data = request.get_json()
        
        if 'smellType' not in data:
            return jsonify({"error": "Missing required field: smellType"}), 400
        
        smell_type = data.get('smellType')
        difficulty = data.get('difficulty', 'medium')
        language = data.get('language', 'java')
        
        # Generate complete mission
        result = code_generator.generate_mission_sequence(smell_type, difficulty, language)
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500

@refactoring_bp.route('/generate/multiple', methods=['POST'])
def generate_multiple_examples():
    """
    Endpoint: POST /api/refactoring/generate/multiple
    
    Generate multiple code examples for variety
    
    Request Body:
    {
        "smellType": "LongMethod",
        "count": 3,
        "language": "java"
    }
    """
    try:
        data = request.get_json()
        
        if 'smellType' not in data:
            return jsonify({"error": "Missing required field: smellType"}), 400
        
        smell_type = data.get('smellType')
        count = data.get('count', 3)
        language = data.get('language', 'java')
        
        # Limit count to prevent abuse
        count = min(count, 10)
        
        # Generate examples
        result = code_generator.generate_multiple_examples(smell_type, count, language)
        
        return jsonify({
            "success": True,
            "data": result,
            "count": len(result)
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500

@refactoring_bp.route('/smells', methods=['GET'])
def get_available_smells():
    """
    Endpoint: GET /api/refactoring/smells
    
    Get list of available code smells with descriptions
    """
    return jsonify({
        "success": True,
        "data": CODE_SMELL_DESCRIPTIONS
    }), 200

@refactoring_bp.route('/random-mission', methods=['GET'])
def get_random_mission():
    """
    Endpoint: GET /api/refactoring/random-mission
    
    Get a random learning mission
    
    Query Parameters:
    - difficulty: easy|medium|hard (optional)
    - language: java|python|javascript (optional, default: java)
    """
    try:
        import random
        
        difficulty = request.args.get('difficulty', random.choice(['easy', 'medium', 'hard']))
        language = request.args.get('language', 'java')
        
        # Pick random smell type
        smell_types = list(CODE_SMELL_DESCRIPTIONS.keys())
        smell_type = random.choice(smell_types)
        
        # Generate mission
        result = code_generator.generate_mission_sequence(smell_type, difficulty, language)
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500
