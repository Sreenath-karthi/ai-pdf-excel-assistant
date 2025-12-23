def chunk_pages(pages, chunk_size=3000):
    chunks, text, page_nums = [], "", []

    for p in pages:
        if len(text) + len(p["text"]) > chunk_size:
            chunks.append({"pages": page_nums.copy(), "text": text})
            text, page_nums = "", []

        text += p["text"]
        page_nums.append(p["page"])

    if text:
        chunks.append({"pages": page_nums, "text": text})

    return chunks
