import unittest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app


class TestApiEndpoints(unittest.TestCase):
    EXPECTED_ENDPOINTS = {
        "/api/v1/questions/generate": {"post"},
        "/api/v1/audio/transcribe": {"post"},
        "/api/v1/passage/playing": {"get"},
        "/api/v1/candidates/agentic-evaluation/grammar": {"post"},
        "/api/v1/candidates/agentic-evaluation/reading": {"post"},
        "/api/v1/candidates/agentic-evaluation/listening": {"post"},
        "/api/v1/health": {"get"},
    }

    def setUp(self):
        self.client = TestClient(app)

        self.qb_execute_patch = patch(
            "app.routes.qb_routes.qb_service.execute_agent",
            new_callable=AsyncMock,
            return_value={"message": "ok", "questions": [], "status": "success"},
        )
        self.eval_execute_patch = patch(
            "app.routes.evaluation_routes.evaluation_service.execute_evaluation",
            new_callable=AsyncMock,
            return_value={
                "message": "Evaluation completed successfully",
                "evaluation_type": "grammar",
                "status": "success",
                "data": {"evaluation": {}},
            },
        )
        self.audio_patch = patch(
            "app.routes.audio_routes.AudioService.transcribe_audio",
            new_callable=AsyncMock,
            return_value={"transcript": "hello", "language": "en"},
        )
        self.tts_patch = patch(
            "app.routes.comprehension_passage_routes.generate_speech",
            new_callable=AsyncMock,
            return_value=b"fake-mp3-bytes",
        )

        self.mock_qb_execute = self.qb_execute_patch.start()
        self.mock_eval_execute = self.eval_execute_patch.start()
        self.mock_audio = self.audio_patch.start()
        self.mock_tts = self.tts_patch.start()

    def tearDown(self):
        self.qb_execute_patch.stop()
        self.eval_execute_patch.stop()
        self.audio_patch.stop()
        self.tts_patch.stop()

    def test_docs_and_openapi_are_available(self):
        docs_response = self.client.get("/docs")
        openapi_response = self.client.get("/openapi.json")

        self.assertEqual(docs_response.status_code, 200)
        self.assertEqual(openapi_response.status_code, 200)

    def test_openapi_contains_every_expected_endpoint_and_method(self):
        response = self.client.get("/openapi.json")
        self.assertEqual(response.status_code, 200)
        paths = response.json().get("paths", {})

        missing_paths = [path for path in self.EXPECTED_ENDPOINTS if path not in paths]
        self.assertEqual(missing_paths, [], msg=f"Missing endpoints in OpenAPI: {missing_paths}")

        mismatched_methods = []
        for path, expected_methods in self.EXPECTED_ENDPOINTS.items():
            actual_methods = set(paths[path].keys())
            if not expected_methods.issubset(actual_methods):
                mismatched_methods.append(
                    {
                        "path": path,
                        "expected": sorted(expected_methods),
                        "actual": sorted(actual_methods),
                    }
                )

        self.assertEqual(
            mismatched_methods,
            [],
            msg=f"Method mismatch for endpoints: {mismatched_methods}",
        )

    def test_global_health_get(self):
        response = self.client.get("/api/v1/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_generate_question_post_comprehension(self):
        payload = {
            "type": "comprehension",
            "topic": "solar system",
            "difficulty": "beginner",
            "count": "5",
        }
        response = self.client.post("/api/v1/questions/generate", json=payload)

        self.assertEqual(response.status_code, 200)
        self.mock_qb_execute.assert_awaited_with("comprehension", "solar system", "beginner", "5")

    def test_generate_question_post_grammar(self):
        payload = {
            "type": "grammar",
            "topic": "present tense",
            "difficulty": "intermediate",
            "count": "3",
        }
        response = self.client.post("/api/v1/questions/generate", json=payload)

        self.assertEqual(response.status_code, 200)
        self.mock_qb_execute.assert_awaited_with("grammar", "present tense", "intermediate", "3")

    def test_generate_question_get_not_allowed(self):
        response = self.client.get("/api/v1/questions/generate")
        self.assertEqual(response.status_code, 405)

    def test_audio_transcribe_post(self):
        files = {"file": ("sample.wav", b"RIFF....WAVE", "audio/wav")}
        response = self.client.post("/api/v1/audio/transcribe", files=files)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"transcript": "hello", "language": "en"})
        self.mock_audio.assert_awaited()

    def test_audio_transcribe_get_not_allowed(self):
        response = self.client.get("/api/v1/audio/transcribe")
        self.assertEqual(response.status_code, 405)

    def test_passage_playing_get(self):
        response = self.client.get("/api/v1/passage/playing")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("content-type"), "audio/mpeg")
        self.assertIn("inline; filename=passage.mp3", response.headers.get("content-disposition", ""))

    def test_passage_playing_post_not_allowed(self):
        response = self.client.post("/api/v1/passage/playing")
        self.assertEqual(response.status_code, 405)

    def test_agentic_evaluation_grammar_post(self):
        payload = {
            "original_passage": "The cat is running.",
            "transcribed_text": "The cat are running.",
        }
        response = self.client.post("/api/v1/candidates/agentic-evaluation/grammar", json=payload)

        self.assertEqual(response.status_code, 200)
        self.mock_eval_execute.assert_awaited_with(
            "grammar", original_passage=payload["original_passage"], transcribed_text=payload["transcribed_text"]
        )

    def test_agentic_evaluation_reading_post(self):
        payload = {
            "original_passage": "The quick brown fox.",
            "transcribed_text": "The quick brown fox.",
            "audio_duration_seconds": 4.2,
            "min_wpm": 130,
            "max_wpm": 180,
        }
        response = self.client.post("/api/v1/candidates/agentic-evaluation/reading", json=payload)

        self.assertEqual(response.status_code, 200)
        self.mock_eval_execute.assert_awaited_with(
            "reading",
            original_passage=payload["original_passage"],
            transcribed_text=payload["transcribed_text"],
            audio_duration_seconds=payload["audio_duration_seconds"],
            min_wpm=payload["min_wpm"],
            max_wpm=payload["max_wpm"],
        )

    def test_agentic_evaluation_listening_post(self):
        payload = {
            "passage": "Water is important.",
            "questions_and_answers": [
                {
                    "question": "Why?",
                    "candidate_answer": "Survival",
                    "correct_answer": "Survival",
                }
            ],
        }
        response = self.client.post("/api/v1/candidates/agentic-evaluation/listening", json=payload)

        self.assertEqual(response.status_code, 200)
        self.mock_eval_execute.assert_awaited_with(
            "listening",
            passage=payload["passage"],
            questions_and_answers=payload["questions_and_answers"],
        )

if __name__ == "__main__":
    unittest.main()
