const InfoPanel = ({type, data}) => {
    if (type === "dictionary") {
        if (data.length === 0) {
            return (
                <p>No definition available.</p>
            )
        }

        return (
            data.map((entry, index) => (
                <div key={index}>
                    <h3>Simplified: {entry.simplified}</h3>
                    <p>Traditional: {entry.traditional}</p>
                    <p>Pinyin: {entry.pinyin}</p>
                    <p>Definitions:</p>
                    {entry.definitions.map((definition, defIndex) => (
                        <div key={defIndex}>{definition}</div>
                    ))}
                </div>
            ))
        );
    } else if (type === "grammar") {
        const analysis = data.analysis;

        if (!analysis) {
            return <p>No grammar analysis available.</p>
        }

        return (
            <div>
                <h3>{analysis.sentence}</h3>
                {analysis.grammar_rule_id ? (
                    <div>
                        <p>Grammar Rule ID: {analysis.grammar_rule_id}</p>
                        <p>Pattern: {analysis.pattern}</p>
                        <p>Name: {analysis.name}</p>

                        {analysis.hsk_level && (
                            <p>HSK {analysis.hsk_level}</p>
                        )}

                        <p>Explanation: {analysis.explanation}</p>
                        <p>Usage: {analysis.usage}</p>

                        {analysis.examples.length > 0 && (
                            <div>
                                <h4>Examples:</h4>
                                <ul>
                                    {analysis.examples.map((example, example_index) => (
                                        <li key={example_index}>
                                            <p>{example.chinese}</p>
                                            <p>{example.translation}</p>
                                        </li>
                                    ))}
                                </ul>
                            </div>
                        )}
                    </div>
                ) : (
                    <p>No grammar pattern found.</p>
                )}
            </div>
        )
    }

    return null;
}

export default InfoPanel;