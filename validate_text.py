from text_system import Heading, Paragraph, Text, TextBuilder


def expect_error(error_type, action):
    try:
        action()
    except error_type:
        return
    raise AssertionError(f"Очікувалася помилка {error_type.__name__}.")


def run_checks():
    builder = TextBuilder()
    root = builder.document
    heading = builder.add_heading("Головна тема", 1)
    section = builder.add_heading("Розділ", 2, parent=heading)
    paragraph = builder.add_paragraph("Вміст розділу", parent=section)
    builder.add_link("Джерело", "https://example.org", parent=section)

    assert isinstance(root, Text)
    assert isinstance(section, Heading)
    assert isinstance(paragraph, Paragraph)
    assert section.elements[0] is paragraph
    assert root.table_of_contents() == "Головна тема\n    Розділ"
    assert "## Розділ\n\nВміст розділу" in builder.render()
    assert "Джерело: https://example.org" in builder.render()

    section.move(0, 1)
    assert section.elements[1] is paragraph
    removed = section.remove(1)
    assert removed is paragraph and removed.parent is None
    section.add(removed)

    expect_error(ValueError, lambda: section.add(heading))  # цикл
    expect_error(ValueError, lambda: root.add(section))  # другий батько
    expect_error(TypeError, lambda: root.add("не елемент"))
    expect_error(TypeError, lambda: builder.add_paragraph("x", parent=paragraph))
    expect_error(ValueError, lambda: builder.add_paragraph("x", parent=Heading("Інший")))

    print("Перевірка пройдена: ієрархія, поліморфний рендеринг, фабрика та зміст працюють.")


if __name__ == "__main__":
    run_checks()
