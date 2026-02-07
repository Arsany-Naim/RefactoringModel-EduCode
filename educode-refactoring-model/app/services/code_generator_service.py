import google.generativeai as genai
import json
from typing import Dict, List
from app.config import Config
import random

class CodeGeneratorService:
    """Service for generating educational code examples with specific code smells"""
    
    def __init__(self):
        """Initialize Gemini API for code generation"""
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
        
        self.generation_config = {
            "temperature": 0.9,  # Higher temperature for more variety
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 4096,
        }
        
        self.safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
        ]
    
    def generate_code_example(self, smell_type: str, difficulty: str = "medium", 
                             theme: str = None, language: str = "java") -> Dict:
        """
        Generate code example with specific code smell for learning
        
        Args:
            smell_type: Type of code smell (LongMethod, DataClass, DuplicateCode, etc.)
            difficulty: easy, medium, hard
            theme: Optional theme (animals, games, ecommerce, social_media, etc.)
            language: Programming language
            
        Returns:
            Dictionary with code example, description, and learning objectives
        """
        if theme is None:
            theme = self._get_random_theme()
        
        prompt = self._build_generation_prompt(smell_type, difficulty, theme, language)
        
        response = self.model.generate_content(
            prompt,
            generation_config=self.generation_config,
            safety_settings=self.safety_settings
        )
        
        return self._parse_generation_response(response.text, smell_type, difficulty, theme)
    
    def generate_mission_sequence(self, smell_type: str, difficulty: str = "medium",
                                 language: str = "java") -> Dict:
        """
        Generate a complete learning mission with progressive examples
        
        Args:
            smell_type: Type of code smell to teach
            difficulty: Overall difficulty level
            language: Programming language
            
        Returns:
            Dictionary with complete mission data including steps
        """
        theme = self._get_random_theme()
        
        # Generate initial bad code
        bad_code = self.generate_code_example(smell_type, difficulty, theme, language)
        
        # Generate refactored good code
        good_code = self._generate_refactored_version(bad_code['code'], smell_type, theme, language)
        
        # Calculate number of steps
        total_steps = self._calculate_mission_steps(smell_type, difficulty)
        
        return {
            "missionId": f"{smell_type}_{theme}_{difficulty}",
            "smellType": smell_type,
            "difficulty": difficulty,
            "theme": theme,
            "totalSteps": total_steps,
            "originalCode": bad_code['code'],
            "refactoredCode": good_code['code'],
            "description": bad_code['description'],
            "learningObjectives": bad_code['learningObjectives'],
            "whatIsWrong": bad_code['whatIsWrong'],
            "expectedImprovements": good_code['improvements']
        }
    
    def generate_multiple_examples(self, smell_type: str, count: int = 3,
                                  language: str = "java") -> List[Dict]:
        """
        Generate multiple code examples for variety
        
        Args:
            smell_type: Type of code smell
            count: Number of examples to generate
            language: Programming language
            
        Returns:
            List of code examples
        """
        examples = []
        difficulties = ["easy", "medium", "hard"]
        themes = [self._get_random_theme() for _ in range(count)]
        
        for i in range(count):
            difficulty = difficulties[i % len(difficulties)]
            theme = themes[i]
            
            example = self.generate_code_example(smell_type, difficulty, theme, language)
            examples.append(example)
        
        return examples
    
    # ========== Private Helper Methods ==========
    
    def _get_random_theme(self) -> str:
        """Get random theme for code examples"""
        themes = [
            "animals", "games", "ecommerce", "social_media", 
            "banking", "school", "library", "restaurant",
            "fitness", "music", "movies", "travel",
            "weather", "sports", "healthcare", "transportation"
        ]
        return random.choice(themes)
    
    def _calculate_mission_steps(self, smell_type: str, difficulty: str) -> int:
        """Calculate number of learning steps based on smell type and difficulty"""
        base_steps = {
            "LongMethod": 5,
            "DataClass": 4,
            "DuplicateCode": 5,
            "LargeClass": 6,
            "LazyClass": 3,
            "LongParameterList": 4,
            "FeatureEnvy": 5,
            "MessageChains": 4,
            "ShotgunSurgery": 5
        }
        
        steps = base_steps.get(smell_type, 4)
        
        # Adjust based on difficulty
        if difficulty == "easy":
            steps = max(3, steps - 1)
        elif difficulty == "hard":
            steps = min(7, steps + 1)
        
        return steps
    
    def _build_generation_prompt(self, smell_type: str, difficulty: str, 
                                 theme: str, language: str) -> str:
        """Build prompt for generating code example"""
        return f"""You are an educational code generator for the EduCode learning game.

Generate a {difficulty} difficulty {language} code example with the "{smell_type}" code smell.

Theme: {theme}
Language: {language}
Code Smell: {smell_type}
Difficulty: {difficulty}

Requirements:
1. Create realistic, themed code that students would find in real projects
2. The code MUST clearly demonstrate the {smell_type} smell
3. Make it educational - students should learn by refactoring it
4. Include 2-3 classes with relationships
5. Use clear variable/method names related to the {theme} theme

Difficulty guidelines:
- easy: Simple example, 1-2 classes, obvious issues
- medium: Moderate complexity, 2-3 classes, requires thought
- hard: Complex example, 3-4 classes, subtle issues

Return ONLY valid JSON:
{{
    "code": "complete {language} code here",
    "description": "Brief description of what this code does",
    "whatIsWrong": "Explanation of the {smell_type} issue in this code",
    "learningObjectives": ["objective1", "objective2", "objective3"],
    "estimatedRefactoringTime": "5-10 minutes"
}}

The code should be complete and runnable.
"""
    
    def _generate_refactored_version(self, bad_code: str, smell_type: str,
                                    theme: str, language: str) -> Dict:
        """Generate the refactored version of the code"""
        prompt = f"""You are an expert code refactoring tutor for EduCode.

Original code with {smell_type} smell:
```{language}
{bad_code}
```

Refactor this code to fix the {smell_type} smell while:
1. Maintaining all functionality
2. Following best practices
3. Making it educational - showing clear improvement
4. Keeping the {theme} theme

Return ONLY valid JSON:
{{
    "code": "refactored {language} code here",
    "improvements": [
        "improvement 1 explanation",
        "improvement 2 explanation",
        "improvement 3 explanation"
    ],
    "keyChanges": [
        "change 1",
        "change 2"
    ]
}}
"""
        
        response = self.model.generate_content(
            prompt,
            generation_config=self.generation_config,
            safety_settings=self.safety_settings
        )
        
        return self._extract_json(response.text)
    
    def _parse_generation_response(self, response_text: str, smell_type: str,
                                   difficulty: str, theme: str) -> Dict:
        """Parse code generation response"""
        data = self._extract_json(response_text)
        
        # Add metadata
        data['smellType'] = smell_type
        data['difficulty'] = difficulty
        data['theme'] = theme
        
        return data
    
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
            raise ValueError(f"Failed to parse JSON response: {e}\nResponse: {text}")


# ========== Code Smell Templates for Reference ==========

CODE_SMELL_DESCRIPTIONS = {
    "LongMethod": {
        "name": "Long Method",
        "description": "A method that has grown too large and does too many things",
        "symptoms": ["Method with 50+ lines", "Multiple levels of nesting", "Hard to understand"],
        "solution": "Extract smaller methods with single responsibilities"
    },
    "DataClass": {
        "name": "Data Class",
        "description": "A class that only contains fields and getters/setters with no behavior",
        "symptoms": ["Only getters and setters", "No business logic", "Other classes manipulate its data"],
        "solution": "Move behavior into the data class"
    },
    "DuplicateCode": {
        "name": "Duplicate Code",
        "description": "Same code structure appears in multiple places",
        "symptoms": ["Copy-pasted code", "Similar logic in different methods", "Repeated patterns"],
        "solution": "Extract common code into reusable methods"
    },
    "LargeClass": {
        "name": "Large Class",
        "description": "A class trying to do too much, violating Single Responsibility Principle",
        "symptoms": ["Too many fields", "Too many methods", "Multiple responsibilities"],
        "solution": "Split into smaller, focused classes"
    },
    "LazyClass": {
        "name": "Lazy Class",
        "description": "A class that doesn't do enough to justify its existence",
        "symptoms": ["Very few methods", "Minimal functionality", "Could be inlined"],
        "solution": "Merge with another class or remove if unnecessary"
    },
    "LongParameterList": {
        "name": "Long Parameter List",
        "description": "Methods with too many parameters are hard to understand and use",
        "symptoms": ["More than 3-4 parameters", "Hard to remember order", "Confusing"],
        "solution": "Create parameter object or use builder pattern"
    },
    "FeatureEnvy": {
        "name": "Feature Envy",
        "description": "A method is more interested in another class than its own",
        "symptoms": ["Excessive calls to other class", "Uses other class's data heavily"],
        "solution": "Move method to the class it's interested in"
    },
    "MessageChains": {
        "name": "Message Chains",
        "description": "Long chains of method calls like a.getB().getC().getD()",
        "symptoms": ["Multiple dots in one line", "Deep navigation", "Tight coupling"],
        "solution": "Introduce delegation methods"
    },
    "ShotgunSurgery": {
        "name": "Shotgun Surgery",
        "description": "Making a change requires modifying many different classes",
        "symptoms": ["Changes spread across many files", "Hard to track all changes"],
        "solution": "Move related code together"
    }
}
