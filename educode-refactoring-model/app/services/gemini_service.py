import google.generativeai as genai
import json
from typing import Dict
from app.config import Config

class GeminiService:
    """Service for interacting with Gemini API for code refactoring"""
    
    def __init__(self):
        """Initialize Gemini API with configuration"""
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
        
        # Generation configuration for consistent responses
        self.generation_config = {
            "temperature": 0.7,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 8192,
        }
        
        # Safety settings
        self.safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
        ]
    
    def analyze_code_structure(self, code: str, language: str = "java") -> Dict:
        """Initial code analysis - extracts structure and identifies issues"""
        prompt = self._build_analysis_prompt(code, language)
        response = self.model.generate_content(
            prompt,
            generation_config=self.generation_config,
            safety_settings=self.safety_settings
        )
        return self._extract_json(response.text)
    
    def get_refactoring_hint(self, code: str, issue_type: str, 
                            current_step: int, total_steps: int,
                            language: str = "java") -> Dict:
        """Get step-by-step refactoring hint for adaptive learning"""
        prompt = self._build_hint_prompt(code, issue_type, current_step, total_steps, language)
        response = self.model.generate_content(
            prompt,
            generation_config=self.generation_config,
            safety_settings=self.safety_settings
        )
        return self._extract_json(response.text)
    
    def validate_refactoring(self, original_code: str, refactored_code: str,
                           expected_improvement: str, language: str = "java") -> Dict:
        """Validate if the refactoring applied by user is correct"""
        prompt = self._build_validation_prompt(original_code, refactored_code, 
                                               expected_improvement, language)
        response = self.model.generate_content(
            prompt,
            generation_config=self.generation_config,
            safety_settings=self.safety_settings
        )
        return self._extract_json(response.text)
    
    def refactor_code_complete(self, code: str, language: str = "java") -> Dict:
        """Complete code refactoring - returns full EduCode JSON structure"""
        prompt = self._build_refactoring_prompt(code, language)
        response = self.model.generate_content(
            prompt,
            generation_config=self.generation_config,
            safety_settings=self.safety_settings
        )
        return self._extract_json(response.text)
    
    def _extract_json(self, text: str) -> Dict:
        """Extract JSON from response text"""
        try:
            # Remove markdown code blocks if present
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]
            return json.loads(text.strip())
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON response: {e}")
    
    def _build_analysis_prompt(self, code: str, language: str) -> str:
        """Build prompt for initial code analysis"""
        return f"""You are an expert {language} code analyzer for EduCode educational game.

Analyze this code and identify classes, code smells, and quality metrics.

Code:
```{language}
{code}
```

Return ONLY valid JSON:
{{
    "classes": [
        {{
            "name": "ClassName",
            "type": "class|interface|enum",
            "methods": ["method1"],
            "attributes": ["attr1"],
            "linesOfCode": 25,
            "primarySmell": "SmellName",
            "smellConfidence": 0.75,
            "recommendations": ["Recommendation 1"]
        }}
    ],
    "totalClasses": 1,
    "cleanCount": 0,
    "smellCount": 1
}}"""
    
    def _build_hint_prompt(self, code: str, issue_type: str, 
                          current_step: int, total_steps: int, language: str) -> str:
        """Build prompt for step-by-step hint"""
        return f"""You are a coding tutor in EduCode. Student is learning to fix {issue_type}.
This is step {current_step} of {total_steps}.

Code:
```{language}
{code}
```

Provide guidance without giving away the solution.

Return ONLY valid JSON:
{{
    "step": {current_step},
    "hint": "Your hint here",
    "explanation": "Why this matters",
    "expectedAction": "What to do next",
    "difficulty": "easy|medium|hard"
}}"""
    
    def _build_validation_prompt(self, original: str, refactored: str, 
                                 expected: str, language: str) -> str:
        """Build prompt for validating refactoring"""
        return f"""Validate student's refactoring in EduCode.

Original:
```{language}
{original}
```

Refactored:
```{language}
{refactored}
```

Expected: {expected}

Return ONLY valid JSON:
{{
    "isCorrect": true|false,
    "score": 85,
    "feedback": "Constructive feedback",
    "remainingIssues": [],
    "praise": "What they did well"
}}"""
    
    def _build_refactoring_prompt(self, code: str, language: str) -> str:
        """Build prompt for complete refactoring matching EduCode JSON format"""
        return f"""Analyze this {language} code for EduCode and return complete analysis.

Code:
```{language}
{code}
```

Calculate metrics (WMC, CBO, DIT, RFC, LCOM) and detect smells.

Colors: Green (0.2,0.8,0.3)=Clean, Orange (0.7,0.5,0.0)=Minor, Red (1.0,0.6,0.0)=Major issues

Return ONLY valid JSON matching EduCode format with all fields from the example below:
{{
    "classes": [{{
        "name": "ClassName",
        "type": "class",
        "methods": ["method1"],
        "constructors": ["public ClassName()"],
        "methodParameters": [{{"parameters": []}}],
        "attributes": ["attr1"],
        "linesOfCode": 20,
        "buildingFloors": 1,
        "buildingWindows": 0,
        "buildingHeight": 1.25,
        "buildingWidth": 0.5,
        "colorR": 0.7,
        "colorG": 0.5,
        "colorB": 0.0,
        "qualityScore": 0.95,
        "primarySmell": "DataClass",
        "smellConfidence": 0.48,
        "allSmells": [{{"name": "DataClass", "confidence": 0.48, "is_primary": true, "description": ""}}],
        "recommendations": ["Move behavior to this class"],
        "wmc": 5,
        "cbo": 0,
        "dit": 0,
        "rfc": 0,
        "lcom": 0.0
    }}],
    "relationships": [{{"from": "Class1", "to": "Class2", "type": "extends"}}],
    "totalClasses": 1,
    "cleanCount": 0,
    "smellCount": 1,
    "averageQuality": 0.95
}}"""
