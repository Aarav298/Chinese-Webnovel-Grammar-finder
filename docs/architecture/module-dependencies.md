```mermaid
flowchart TD
    subgraph API["API Layer"]
        Main["main.py"]
    end

    subgraph Application["Application Services"]
        Chapter["chapter_service.py"]
        Analysis["analysis_service.py"]
    end

    subgraph Supporting["Supporting Services"]
        Cache["cache_service.py"]
        Extraction["extraction_service.py"]
        Grammar["grammar_service.py"]
        Gemini["gemini_service.py"]
        Segmentation["segmentation_service.py"]
    end

    subgraph Models["Data Models"]
        AnalysisModel["models/analysis.py"]
        GrammarModel["models/grammar.py"]
        CacheModel["models/cache.py"]
        ChapterModel["models/chapter.py"]
    end

    subgraph Infrastructure["Infrastructure and Configuration"]
        Database["database.py"]
        Versions["cache_versions.py"]
    end

    Main --> Chapter
    Main --> Analysis
    Main --> Gemini
    Main --> Extraction
    Main --> Database
    Main --> AnalysisModel

    Chapter --> Analysis
    Chapter --> Cache
    Chapter --> Extraction
    Chapter --> AnalysisModel
    Chapter --> Versions

    Analysis --> Grammar
    Analysis --> Gemini
    Analysis --> Segmentation
    Analysis --> AnalysisModel

    Cache --> CacheModel
    Cache --> AnalysisModel
    Cache --> Versions

    Grammar --> GrammarModel
    Gemini --> GrammarModel

    CacheModel --> AnalysisModel
    AnalysisModel --> GrammarModel
    ChapterModel --> AnalysisModel
```