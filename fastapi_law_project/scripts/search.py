import sys

from app.rag.retriever import citation, retrieve


def main(question: str, k: int = 5) -> None:
    for rank, hit in enumerate(retrieve(question, k=k), start=1):
        preview = hit.text.replace("\n", " ")[:160]
        print(f"{rank}. [{hit.score:.3f}] {citation(hit.metadata)}")
        print(f"   {preview}...\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Cách dùng: python -m scripts.search "câu hỏi"')
    main(sys.argv[1])