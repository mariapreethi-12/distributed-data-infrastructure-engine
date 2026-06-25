from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH = 1600
HEIGHT = 1000
BG = (248, 250, 252)
INK = (15, 23, 42)
MUTED = (71, 85, 105)
BLUE = (37, 99, 235)
GREEN = (22, 163, 74)
AMBER = (217, 119, 6)
PURPLE = (124, 58, 237)
RED = (220, 38, 38)
CARD = (255, 255, 255)
BORDER = (203, 213, 225)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def rounded_box(draw, xy, fill, outline=BORDER, radius=28, width=3):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def centered_text(draw, xy, text, fill=INK, size=34, bold=False):
    fnt = font(size, bold)
    box = draw.textbbox((0, 0), text, font=fnt)
    x = xy[0] + (xy[2] - xy[0] - (box[2] - box[0])) / 2
    y = xy[1] + (xy[3] - xy[1] - (box[3] - box[1])) / 2
    draw.text((x, y), text, font=fnt, fill=fill)


def label(draw, x, y, text, size=28, fill=MUTED, bold=False):
    draw.text((x, y), text, font=font(size, bold), fill=fill)


def arrow(draw, start, end, color=INK):
    draw.line([start, end], fill=color, width=5)
    x1, y1 = start
    x2, y2 = end
    if x2 >= x1:
        points = [(x2, y2), (x2 - 18, y2 - 12), (x2 - 18, y2 + 12)]
    else:
        points = [(x2, y2), (x2 + 18, y2 - 12), (x2 + 18, y2 + 12)]
    draw.polygon(points, fill=color)


def elbow_arrow(draw, points, color=INK):
    for start, end in zip(points, points[1:]):
        draw.line([start, end], fill=color, width=5)
    x2, y2 = points[-1]
    x1, _ = points[-2]
    if x2 >= x1:
        head = [(x2, y2), (x2 - 18, y2 - 12), (x2 - 18, y2 + 12)]
    else:
        head = [(x2, y2), (x2 + 18, y2 - 12), (x2 + 18, y2 + 12)]
    draw.polygon(head, fill=color)


def main() -> None:
    out = Path("assets/distributed-data-infrastructure-architecture.png")
    out.parent.mkdir(parents=True, exist_ok=True)

    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    label(draw, 90, 65, "Distributed Data Infrastructure Engine", size=54, fill=INK, bold=True)
    label(draw, 92, 132, "C++ indexing core + Java ingestion pipeline + Python FastAPI + PostgreSQL + Docker", size=28)

    boxes = {
        "raw": (90, 260, 335, 410),
        "java": (420, 240, 705, 430),
        "jsonl": (790, 260, 1035, 410),
        "api": (1115, 225, 1485, 455),
        "pg": (1115, 560, 1485, 760),
        "cpp": (420, 555, 705, 790),
        "metrics": (90, 585, 335, 790),
        "ci": (790, 585, 1035, 790),
    }

    rounded_box(draw, boxes["raw"], CARD, BLUE)
    centered_text(draw, (90, 270, 335, 330), "Raw Records", BLUE, 34, True)
    label(draw, 128, 340, "CSV / structured feeds", 24)
    label(draw, 128, 372, "high-volume batches", 24)

    rounded_box(draw, boxes["java"], CARD, GREEN)
    centered_text(draw, (420, 250, 705, 310), "Java Ingestor", GREEN, 34, True)
    label(draw, 468, 330, "validate", 24)
    label(draw, 468, 362, "normalize", 24)
    label(draw, 468, 394, "dead-letter rejects", 24)

    rounded_box(draw, boxes["jsonl"], CARD, AMBER)
    centered_text(draw, (790, 270, 1035, 330), "JSONL Batch", AMBER, 34, True)
    label(draw, 842, 340, "query-ready", 24)
    label(draw, 842, 372, "streamable records", 24)

    rounded_box(draw, boxes["api"], CARD, PURPLE)
    centered_text(draw, (1115, 245, 1485, 310), "Python FastAPI", PURPLE, 36, True)
    label(draw, 1180, 340, "REST queries", 24)
    label(draw, 1180, 374, "aggregations", 24)
    label(draw, 1180, 408, "health + /metrics", 24)

    rounded_box(draw, boxes["pg"], CARD, BLUE)
    centered_text(draw, (1115, 580, 1485, 640), "PostgreSQL", BLUE, 36, True)
    label(draw, 1190, 668, "B-tree + GIN indexes", 24)
    label(draw, 1190, 702, "durable source of truth", 24)

    rounded_box(draw, boxes["cpp"], CARD, RED)
    centered_text(draw, (420, 575, 705, 640), "C++ Indexer", RED, 36, True)
    label(draw, 465, 675, "hash maps + cache", 24)
    label(draw, 465, 709, "top-k scoring", 24)
    label(draw, 465, 743, "graph traversal", 24)

    rounded_box(draw, boxes["metrics"], CARD, AMBER)
    centered_text(draw, (90, 610, 335, 670), "Observability", AMBER, 34, True)
    label(draw, 128, 700, "latency counters", 24)
    label(draw, 128, 732, "batch audit trail", 24)

    rounded_box(draw, boxes["ci"], CARD, GREEN)
    centered_text(draw, (790, 610, 1035, 670), "CI/CD", GREEN, 34, True)
    label(draw, 825, 700, "C++ / Java / Python", 24)
    label(draw, 825, 732, "Docker validation", 24)

    arrow(draw, (335, 335), (420, 335), BLUE)
    arrow(draw, (705, 335), (790, 335), GREEN)
    arrow(draw, (1035, 335), (1115, 335), AMBER)
    arrow(draw, (1300, 455), (1300, 560), PURPLE)
    elbow_arrow(draw, [(900, 410), (900, 505), (705, 620)], RED)
    elbow_arrow(draw, [(705, 650), (760, 650), (760, 835), (1300, 835), (1300, 760)], RED)
    arrow(draw, (335, 675), (420, 675), AMBER)
    elbow_arrow(draw, [(1035, 675), (1075, 675), (1075, 805), (1200, 805), (1200, 760)], GREEN)

    rounded_box(draw, (90, 850, 1485, 925), (239, 246, 255), (147, 197, 253), radius=22, width=2)
    centered_text(
        draw,
        (90, 852, 1485, 923),
        "Benchmark: indexed lookup improved retrieval latency by 99.49% on a 50k-record smoke run",
        BLUE,
        28,
        True,
    )

    image.save(out)
    print(out)


if __name__ == "__main__":
    main()
