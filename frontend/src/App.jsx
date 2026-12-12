import {useState, useEffect} from 'react';
import ChapterReader from './components/ChapterReader';
import {importDictionary, getInstalledDictionaryVersion} from './services/dictionaryDatabase';
import './App.css'

const App = () => {
    const [text, setText] = useState("");
    const [url, setUrl] = useState("");
    const [loading, setLoading] = useState(false);
    const [analyses, setAnalyses] = useState([]);
    const [chapter, setChapter] = useState(null);
    const [error, setError] = useState("");
    const [dictionaryLoading, setDictionaryLoading] = useState(false);
    const [dictionaryError, setDictionaryError] = useState("");

    useEffect(() => {
        const initializeDictionary = async () => {
            setDictionaryLoading(true);

            try {
                const installedVersion = await getInstalledDictionaryVersion();

                if (installedVersion !== null) {
                    return;
                }

                const response = await fetch('http://localhost:8000/dictionary');

                if (!response.ok) {
                    throw new Error(`Error: ${response.status}`);
                }

                const dataset = await response.json();
                
                await importDictionary(dataset);
            } catch (error) {
                setDictionaryError(error.message);
            } finally {
                setDictionaryLoading(false);
            }

        }

        initializeDictionary();
    }, []);

    const handleSubmit = async (e, isUrlRequest) => {
        e.preventDefault();
        setLoading(true);
        setError("");
        setAnalyses([]);
        setChapter(null);
        
        try {
            let response;
            if (isUrlRequest) {
                response = await fetch('http://127.0.0.1:8000/analyze-url', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({'url': url})
                })

                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.detail || "Request failed");
                }

                const result = await response.json();
                setChapter(result)

            }
            else {
                response = await fetch('http://127.0.0.1:8000/analyze', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({'text': text})
                })

                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.detail || "Request failed");
                }

                const result = await response.json();
                setAnalyses(result.analyses);
            }

        } catch (error) {
            setError(error.message);

        } finally {
            setLoading(false);
        }
    }

    return (
        <div>
            <h1>Chinese Reader</h1>

            <form onSubmit={(e) => handleSubmit(e, true)}>
                <input type="url" placeholder="Enter the url of the chapter to analyze" value={url} onChange={(e) => {setUrl(e.target.value)}}/>
                <button disabled={loading} type="submit"> {loading ? "Analyzing..." : "Analyze"} </button>
            </form>

            <form onSubmit={(e) => handleSubmit(e, false)}>
                <textarea rows="5" placeholder="Enter the text to analyze" value={text} onChange={(e) => {setText(e.target.value)}} ></textarea>
                <button disabled={loading} type="submit"> {loading ? "Analyzing..." : "Analyze"} </button>
            </form>
            
            {error.length !== 0 && (
                <div>
                    <h2>Error:</h2>
                    <p>{error}</p>
                </div>
            )}

            {chapter !== null && (
                <ChapterReader chapter={chapter} />
            )}
        </div>
    )
}

export default App;