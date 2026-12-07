from backend.app.services.sentence_segmentation_service import segment_text

def test_segment_text_normal():
    sentence = "我喜欢苹果"
    tokens = segment_text(sentence)
    assert "".join(tokens) == sentence

def test_segment_text_punctuation():
    sentence = "我喜欢苹果。"
    tokens = segment_text(sentence)
    assert "".join(tokens) == sentence

def test_segment_text_empty():
    sentence = ""
    tokens = segment_text(sentence)
    assert "".join(tokens) == sentence

def test_segment_text_spaces():
    sentence = "我 喜欢 苹 果。"
    tokens = segment_text(sentence)
    assert "".join(tokens) == sentence