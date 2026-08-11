from app.evaluation.dataset import EvaluationCase


def test_evaluator_computes_persists_and_serves_metrics(client, research_pdf_bytes):
    uploaded = client.post("/api/documents/upload", files={"file": ("study.pdf", research_pdf_bytes, "application/pdf")})
    assert uploaded.status_code == 201
    document_id = uploaded.json()["document"]["id"]

    from app.core.config import get_settings
    from app.db.database import SessionLocal
    from app.evaluation.evaluator import RAGEvaluator

    with SessionLocal() as db:
        result = RAGEvaluator(db, get_settings()).evaluate_and_store([EvaluationCase(question="What methodology is evaluated?", expected_answer="BM25 and embedding retrieval.", expected_document=document_id, expected_pages=[1])], "test-questions.json")
        assert result.question_count == 1
        assert result.retrieval_recall == 1.0
        assert result.citation_accuracy == 1.0

    response = client.get("/api/evaluation")
    assert response.status_code == 200
    body = response.json()
    assert body["dataset_name"] == "test-questions.json"
    assert body["question_count"] == 1
    assert 0 <= body["faithfulness"] <= 1


def test_evaluation_dataset_validation(tmp_path):
    from app.evaluation.dataset import load_dataset

    dataset = tmp_path / "questions.json"
    dataset.write_text('[{"question":"What was measured?","expected_answer":"","expected_document":"doc","expected_pages":[1]}]', encoding="utf-8")
    cases = load_dataset(dataset)
    assert cases[0].expected_pages == [1]
