import { useState } from "react";
import type { FormEvent } from "react";
import SessionControls from "./SessionControls";

type AnswerResponse = {
    status: string;
    answer?: string;
    source_slug?: string;
    sources?: { slug: string; title: string }[];
};

function App() {
    const [question, setQuestion] = useState("");
    const [pending, setPending] = useState(false);
    const [message, setMessage] = useState("");
    const [source, setSource] = useState("");

    async function ask(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        if (!question.trim()) return;

        const csrfToken = document.cookie
            .split("; ")
            .find((cookie) => cookie.startsWith("csrftoken="))
            ?.slice("csrftoken=".length);

        setSource("");
        if (!csrfToken) {
            setMessage("Sign in before asking a question.");
            return;
        }

        setPending(true);
        setMessage("Searching support documents…");

        try {
            const response = await fetch("/api/ask/", {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken,
                },
                body: JSON.stringify({
                    question: question.trim(),
                    search_mode: "hybrid",
                    generate_answer: true,
                }),
            });

            if (response.status === 401 || response.status === 403) {
                setMessage("Sign in again and retry.");
                return;
            }

            const result: AnswerResponse = await response.json();
            if (!response.ok) {
                setMessage(
                    "The assistant is temporarily unavailable. Try again.",
                );
                return;
            }

            setMessage(
                result.answer ??
                    "I couldn’t find an answer in the support documents.",
            );
            setSource(
                result.sources?.find((item) => item.slug === result.source_slug)
                    ?.title ?? "",
            );
        } catch {
            setMessage(
                "Couldn’t reach the assistant. Check that Django is running.",
            );
        } finally {
            setPending(false);
        }
    }

    return (
        <div className="app-shell">
            <header className="topbar">
                <span className="app-name">Document Support Assistant</span>
                <div className="session-controls">
                    <SessionControls />
                </div>
            </header>

            <main className="workspace">
                <h1>Ask your support documents</h1>
                <p className="intro">
                    Find answers backed by your support knowledge base.
                </p>

                <section className="question-card" aria-label="Ask a question">
                    <form onSubmit={ask}>
                        <label htmlFor="question">Your question</label>
                        <textarea
                            id="question"
                            value={question}
                            onChange={(event) =>
                                setQuestion(event.target.value)
                            }
                            placeholder="What do you need help with?"
                            rows={3}
                            maxLength={500}
                            readOnly={pending}
                            required
                        />
                        <div className="question-actions">
                            <button
                                className="primary-button"
                                type="submit"
                                disabled={pending || !question.trim()}
                            >
                                {pending ? "Searching…" : "Ask"}
                            </button>
                        </div>
                    </form>

                    <div className="examples">
                        <p>Try an example</p>
                        <div className="example-list">
                            {[
                                "Regain access to my account",
                                "How do I cancel my subscription?",
                            ].map((example) => (
                                <button
                                    key={example}
                                    type="button"
                                    className="example-button"
                                    onClick={() => setQuestion(example)}
                                    disabled={pending}
                                >
                                    {example}
                                </button>
                            ))}
                        </div>
                    </div>
                </section>

                <div role="status" aria-atomic="true">
                    {message && (
                        <section
                            className="answer-card"
                            aria-label={source ? "Answer" : "Result"}
                        >
                            {source && <h2>Answer</h2>}
                            <p>{message}</p>
                            {source && (
                                <p className="answer-source">
                                    <strong>Source</strong> {source}
                                </p>
                            )}
                        </section>
                    )}
                </div>
            </main>
        </div>
    );
}

export default App;
