```mermaid
flowchart TD
    subgraph Frontend["Presentation Layer"]
        React["React Frontend"]
    end

    subgraph Backend["Backend Application"]
        subgraph API["API Layer"]
            Routes["FastAPI Routes"]
            Lifespan["Application Lifespan"]
        end

        subgraph Services["Application Services"]
            Chapter["Chapter Service"]
            Analysis["Analysis Service"]
        end

        subgraph Components["Supporting Services"]
            Cache["Cache Service"]
            Grammar["Grammar Service"]
            Extraction["Extraction Service"]
            GeminiService["Gemini Service"]
            Segmentation["Segmentation Service"]
        end

        Database["Database Module"]
    end

    subgraph Storage["Data Storage"]
        Mongo[("MongoDB Atlas")]
    end

    subgraph External["External Systems"]
        Website["Supported Chapter Websites"]
        GeminiAPI["Gemini API"]
    end

    React -->|"HTTP / JSON"| Routes

    Routes -->|"POST /analyze-url"| Chapter
    Routes -->|"POST /analyze"| Analysis

    Chapter --> Cache
    Chapter --> Extraction
    Chapter --> Analysis

    Analysis --> Grammar
    Analysis --> GeminiService
    Analysis --> Segmentation

    Cache -->|"Collection operations"| Mongo
    Grammar -->|"Collection operations"| Mongo

    Lifespan --> Database
    Database -->|"Create client"| Mongo

    Extraction --> Website
    GeminiService --> GeminiAPI
```