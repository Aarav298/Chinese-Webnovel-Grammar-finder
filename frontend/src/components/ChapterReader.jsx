import { useState, useRef } from 'react';
import InfoPanel from './InfoPanel';
import { getDictionaryEntries } from '../services/dictionaryDatabase';

const ChapterReader = ({ chapter }) => {
    const [selectedInfo, setSelectedInfo] = useState(null);
    const clickTimer = useRef(null);

    if (!chapter) {
        return null;
    }

    const handleTokenClick = async (token) => {
        clearTimeout(clickTimer.current);

        clickTimer.current = setTimeout(async () => {    
            const result = await getDictionaryEntries(token);
            setSelectedInfo({
                type: "dictionary",
                data: result
            });
        }, 250)
    };

    const handleSentenceDoubleClick = (sentence) => {
        clearTimeout(clickTimer.current);

        setSelectedInfo({
            type: "grammar",
            data: sentence
        });
    };

    return (
        <main className="chapter-reader">

            {selectedInfo && (
                <div className="reader-info-panel">
                    <button onClick={() => {
                        clearTimeout(clickTimer.current);
                        setSelectedInfo(null)
                    }}>
                        Close
                    </button>

                    <InfoPanel type={selectedInfo.type} data={selectedInfo.data} />
                </div>
            )}

            {chapter.paragraphs.map((paragraph, paragraphIndex) => (
                <div className="chapter-paragraph" key={paragraphIndex}>
                    {paragraph.sentences.map(sentence => (
                        <span className="chapter-sentence" key={sentence.index} onDoubleClick={() => handleSentenceDoubleClick(sentence)}>
                            {sentence.tokens.map((token, tokenIndex) => (
                                <span key={tokenIndex} onClick={() => handleTokenClick(token)}>{token}</span>
                            ))}
                        </span>
                    ))}
                </div>
            ))}
        </main>
    );
};

export default ChapterReader;