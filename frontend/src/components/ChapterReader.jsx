
const ChapterReader = ({ chapter }) => {
    if (!chapter) {
        return null;
    }

    return (
        <main className="chapter-reader">
            {chapter.paragraphs.map((paragraph, paragraphIndex) => (
                <div className="chapter-paragraph" key={paragraphIndex}>
                    {paragraph.sentences.map(sentence => (
                        <span className="chapter-sentence" key={sentence.index}>
                            {sentence.tokens.map((token, tokenIndex) => (
                                <span key={tokenIndex}>{token}</span>
                            ))}
                        </span>
                    ))}
                </div>
            ))}
        </main>
    );
};

export default ChapterReader;