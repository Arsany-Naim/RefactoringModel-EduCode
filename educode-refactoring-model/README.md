# EduCode Refactoring Model API

Flask-based backend service that uses Google's Gemini API to provide code refactoring analysis and adaptive learning hints for the EduCode educational game.

## 🚀 Quick Start

### 1. Get Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy your API key (starts with `AIzaSy...`)

### 2. Setup Project

```bash
# Clone/Download project
cd educode-refactoring-model

# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
cp .env.example .env

# Edit .env and add your Gemini API key
# Replace 'your_api_key_here' with your actual API key
```

### 3. Configure API Key

Edit `.env` file:
```env
GEMINI_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXX  # Your actual key here
GEMINI_MODEL=gemini-1.5-pro-latest
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key
HOST=0.0.0.0
PORT=5000
```

### 4. Run the Server

```bash
python run.py
```

Expected output:
```
 * Serving Flask app 'run'
 * Debug mode: on
 * Running on http://0.0.0.0:5000
```

### 5. Test API

```bash
# Health check
curl http://localhost:5000/api/refactoring/health

# Analyze code
curl -X POST http://localhost:5000/api/refactoring/analyze \
  -H "Content-Type: application/json" \
  -d '{"code": "public class Animal { private String name; }", "language": "java"}'
```

## 📡 API Endpoints

### POST /api/refactoring/analyze
Analyze code structure and identify code smells.

**Request:**
```json
{
  "code": "public class MyClass { ... }",
  "language": "java"
}
```

### POST /api/refactoring/refactor
Complete refactoring with full EduCode JSON format.

**Request:**
```json
{
  "code": "public class Cat extends Animal { ... }",
  "language": "java"
}
```

### POST /api/refactoring/hint
Get adaptive learning hint for specific step.

**Request:**
```json
{
  "code": "public void longMethod() { ... }",
  "issueType": "LongMethod",
  "currentStep": 1,
  "totalSteps": 5,
  "language": "java"
}
```

### POST /api/refactoring/validate
Validate student's refactoring attempt.

**Request:**
```json
{
  "originalCode": "...",
  "refactoredCode": "...",
  "expectedImprovement": "Extract method",
  "language": "java"
}
```

### GET /api/refactoring/health
Health check endpoint.

## 🎮 Unity Integration

### Unity HTTP Client Script

```csharp
using UnityEngine.Networking;
using System.Collections;

public class RefactoringAPIClient : MonoBehaviour
{
    private string baseURL = "http://localhost:5000/api/refactoring";
    
    public void GetHint(string code, string issueType, int step, int totalSteps)
    {
        StartCoroutine(RequestHint(code, issueType, step, totalSteps));
    }
    
    IEnumerator RequestHint(string code, string issueType, int step, int total)
    {
        var request = new {
            code = code,
            issueType = issueType,
            currentStep = step,
            totalSteps = total,
            language = "java"
        };
        
        string jsonData = JsonUtility.ToJson(request);
        
        using (UnityWebRequest www = new UnityWebRequest(baseURL + "/hint", "POST"))
        {
            byte[] bodyRaw = System.Text.Encoding.UTF8.GetBytes(jsonData);
            www.uploadHandler = new UploadHandlerRaw(bodyRaw);
            www.downloadHandler = new DownloadHandlerBuffer();
            www.SetRequestHeader("Content-Type", "application/json");
            
            yield return www.SendWebRequest();
            
            if (www.result == UnityWebRequest.Result.Success)
            {
                Debug.Log("Hint received: " + www.downloadHandler.text);
                // Parse and use the hint in your game
            }
            else
            {
                Debug.LogError("Error: " + www.error);
            }
        }
    }
}
```

## 🧪 Testing

```bash
# Run tests
pytest tests/

# Test with Postman
# Import the API endpoints and test each one
```

## 📁 Project Structure

```
educode-refactoring-model/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration
│   ├── controllers/             # API endpoints
│   │   └── refactoring_controller.py
│   ├── services/                # Business logic
│   │   └── gemini_service.py    # Gemini API integration
│   ├── models/                  # Data models
│   └── utils/                   # Utilities
│       └── validators.py        # Input validation
├── tests/                       # Test files
├── .env.example                 # Environment template
├── .gitignore                  # Git ignore rules
├── requirements.txt             # Python dependencies
├── run.py                      # Application entry point
└── README.md                   # This file
```

## 🔐 Security Notes

- **Never commit .env file** to version control
- Use environment variables for API keys
- In production, restrict CORS to specific origins
- Set up rate limiting for API calls
- Use HTTPS in production

## 🚀 Production Deployment

1. **Set environment to production:**
   ```bash
   export FLASK_ENV=production
   ```

2. **Use a production server (Gunicorn):**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 run:app
   ```

3. **Set up reverse proxy (Nginx):**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

## 📝 Example Usage

See `REFACTORING_MODEL_TUTORIAL.md` for complete step-by-step tutorial including:
- Detailed Gemini API setup
- Adaptive learning implementation
- Unity integration examples
- Testing strategies

## 🐛 Troubleshooting

**API Key Error:**
- Verify your API key is correct in .env
- Check Google AI Studio for key status
- Ensure no extra spaces in .env file

**Module Not Found:**
- Activate virtual environment
- Run `pip install -r requirements.txt`

**Connection Refused from Unity:**
- Check Flask server is running
- Verify IP address and port
- Disable firewall if testing locally

## 📚 Additional Resources

- [Gemini API Documentation](https://ai.google.dev/docs)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Unity Networking Documentation](https://docs.unity3d.com/Manual/UnityWebRequest.html)

## 📄 License

MIT License - See LICENSE file for details

## 👥 Support

For issues or questions:
1. Check the tutorial: `REFACTORING_MODEL_TUTORIAL.md`
2. Review example code in `tests/`
3. Check API endpoint documentation above
