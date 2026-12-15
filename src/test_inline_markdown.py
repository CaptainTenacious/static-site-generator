import unittest

from inline_markdown import (
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
)
from textnode import TextNode, TextType


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_code(self):
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_bold(self):
        node = TextNode("This is text with a **bolded** word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded", TextType.BOLD),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_italic(self):
        node = TextNode("This is text with an _italic_ word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_multiple_delimited_sections(self):
        node = TextNode(
            "This is text with a **bolded** word and **another**", TextType.TEXT
        )
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded", TextType.BOLD),
                TextNode(" word and ", TextType.TEXT),
                TextNode("another", TextType.BOLD),
            ],
        )

    def test_multiword_section(self):
        node = TextNode(
            "This is text with a **bolded word** and **another**", TextType.TEXT
        )
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded word", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("another", TextType.BOLD),
            ],
        )

    def test_delimiter_at_start(self):
        node = TextNode("**Bold** at the start", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("Bold", TextType.BOLD),
                TextNode(" at the start", TextType.TEXT),
            ],
        )

    def test_delimiter_at_end(self):
        node = TextNode("Ends with `code`", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(
            new_nodes,
            [
                TextNode("Ends with ", TextType.TEXT),
                TextNode("code", TextType.CODE),
            ],
        )

    def test_whole_text_delimited(self):
        node = TextNode("_all italic_", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertEqual(new_nodes, [TextNode("all italic", TextType.ITALIC)])

    def test_no_delimiter(self):
        node = TextNode("Just plain text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(new_nodes, [TextNode("Just plain text", TextType.TEXT)])

    def test_non_text_nodes_unchanged(self):
        nodes = [
            TextNode("already bold", TextType.BOLD),
            TextNode("a `code` b", TextType.ITALIC),
            TextNode("link", TextType.LINK, "https://www.boot.dev"),
        ]
        new_nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
        self.assertEqual(new_nodes, nodes)

    def test_multiple_old_nodes(self):
        nodes = [
            TextNode("First `one`", TextType.TEXT),
            TextNode("bold stays", TextType.BOLD),
            TextNode("`two` second", TextType.TEXT),
        ]
        new_nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
        self.assertEqual(
            new_nodes,
            [
                TextNode("First ", TextType.TEXT),
                TextNode("one", TextType.CODE),
                TextNode("bold stays", TextType.BOLD),
                TextNode("two", TextType.CODE),
                TextNode(" second", TextType.TEXT),
            ],
        )

    def test_bold_then_italic(self):
        node = TextNode("**bold** and _italic_", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        new_nodes = split_nodes_delimiter(new_nodes, "_", TextType.ITALIC)
        self.assertEqual(
            new_nodes,
            [
                TextNode("bold", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
            ],
        )

    def test_bold_and_code(self):
        node = TextNode("Run **this** with `python3 main.py` now", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        new_nodes = split_nodes_delimiter(new_nodes, "`", TextType.CODE)
        self.assertEqual(
            new_nodes,
            [
                TextNode("Run ", TextType.TEXT),
                TextNode("this", TextType.BOLD),
                TextNode(" with ", TextType.TEXT),
                TextNode("python3 main.py", TextType.CODE),
                TextNode(" now", TextType.TEXT),
            ],
        )

    def test_adjacent_sections(self):
        node = TextNode("`a``b`", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(
            new_nodes,
            [TextNode("a", TextType.CODE), TextNode("b", TextType.CODE)],
        )

    def test_empty_list(self):
        self.assertEqual(split_nodes_delimiter([], "**", TextType.BOLD), [])

    def test_does_not_mutate_input(self):
        nodes = [TextNode("a `b` c", TextType.TEXT)]
        split_nodes_delimiter(nodes, "`", TextType.CODE)
        self.assertEqual(nodes, [TextNode("a `b` c", TextType.TEXT)])

    def test_unclosed_delimiter_raises(self):
        node = TextNode("This has an `unclosed code block", TextType.TEXT)
        with self.assertRaises(ValueError):
            split_nodes_delimiter([node], "`", TextType.CODE)

    def test_unclosed_bold_raises(self):
        node = TextNode("**one** and **two", TextType.TEXT)
        with self.assertRaises(ValueError):
            split_nodes_delimiter([node], "**", TextType.BOLD)


class TestExtractMarkdownImages(unittest.TestCase):
    def test_single_image(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_multiple_images(self):
        text = "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        self.assertListEqual(
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg"),
            ],
            extract_markdown_images(text),
        )

    def test_no_images(self):
        self.assertListEqual([], extract_markdown_images("Just plain text"))

    def test_ignores_links(self):
        text = "A [link](https://www.boot.dev) and ![img](https://example.com/a.png)"
        self.assertListEqual(
            [("img", "https://example.com/a.png")], extract_markdown_images(text)
        )

    def test_empty_alt_text(self):
        self.assertListEqual(
            [("", "https://example.com/a.png")],
            extract_markdown_images("![](https://example.com/a.png)"),
        )


class TestExtractMarkdownLinks(unittest.TestCase):
    def test_single_link(self):
        matches = extract_markdown_links("Go [to boot dev](https://www.boot.dev)")
        self.assertListEqual([("to boot dev", "https://www.boot.dev")], matches)

    def test_multiple_links(self):
        text = "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        self.assertListEqual(
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
            extract_markdown_links(text),
        )

    def test_no_links(self):
        self.assertListEqual([], extract_markdown_links("Just plain text"))

    def test_ignores_images(self):
        text = "An ![image](https://example.com/a.png) and a [link](https://www.boot.dev)"
        self.assertListEqual(
            [("link", "https://www.boot.dev")], extract_markdown_links(text)
        )

    def test_link_at_start(self):
        self.assertListEqual(
            [("start", "https://www.boot.dev")],
            extract_markdown_links("[start](https://www.boot.dev) of the text"),
        )

    def test_brackets_without_url_ignored(self):
        self.assertListEqual([], extract_markdown_links("Not a link [just brackets]"))


class TestSplitNodesImage(unittest.TestCase):
    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            split_nodes_image([node]),
        )

    def test_image_only(self):
        node = TextNode("![cat](https://example.com/cat.png)", TextType.TEXT)
        self.assertListEqual(
            [TextNode("cat", TextType.IMAGE, "https://example.com/cat.png")],
            split_nodes_image([node]),
        )

    def test_image_at_start_with_trailing_text(self):
        node = TextNode("![cat](https://example.com/cat.png) is cute", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("cat", TextType.IMAGE, "https://example.com/cat.png"),
                TextNode(" is cute", TextType.TEXT),
            ],
            split_nodes_image([node]),
        )

    def test_adjacent_images(self):
        node = TextNode(
            "![a](https://example.com/a.png)![b](https://example.com/b.png)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("a", TextType.IMAGE, "https://example.com/a.png"),
                TextNode("b", TextType.IMAGE, "https://example.com/b.png"),
            ],
            split_nodes_image([node]),
        )

    def test_same_image_twice(self):
        node = TextNode(
            "![x](https://example.com/x.png) mid ![x](https://example.com/x.png) end",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("x", TextType.IMAGE, "https://example.com/x.png"),
                TextNode(" mid ", TextType.TEXT),
                TextNode("x", TextType.IMAGE, "https://example.com/x.png"),
                TextNode(" end", TextType.TEXT),
            ],
            split_nodes_image([node]),
        )

    def test_no_images(self):
        node = TextNode("Just plain text", TextType.TEXT)
        self.assertListEqual([node], split_nodes_image([node]))

    def test_links_left_alone(self):
        node = TextNode("A [link](https://www.boot.dev) here", TextType.TEXT)
        self.assertListEqual([node], split_nodes_image([node]))

    def test_non_text_nodes_unchanged(self):
        nodes = [
            TextNode("bold ![x](https://example.com/x.png)", TextType.BOLD),
            TextNode("code", TextType.CODE),
        ]
        self.assertListEqual(nodes, split_nodes_image(nodes))

    def test_multiple_old_nodes(self):
        nodes = [
            TextNode("one ![a](https://example.com/a.png)", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode("![b](https://example.com/b.png) two", TextType.TEXT),
        ]
        self.assertListEqual(
            [
                TextNode("one ", TextType.TEXT),
                TextNode("a", TextType.IMAGE, "https://example.com/a.png"),
                TextNode("bold", TextType.BOLD),
                TextNode("b", TextType.IMAGE, "https://example.com/b.png"),
                TextNode(" two", TextType.TEXT),
            ],
            split_nodes_image(nodes),
        )


class TestSplitNodesLink(unittest.TestCase):
    def test_split_links(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode(
                    "to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"
                ),
            ],
            split_nodes_link([node]),
        )

    def test_link_with_trailing_text(self):
        node = TextNode("Go [here](https://www.boot.dev) now", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("Go ", TextType.TEXT),
                TextNode("here", TextType.LINK, "https://www.boot.dev"),
                TextNode(" now", TextType.TEXT),
            ],
            split_nodes_link([node]),
        )

    def test_link_only(self):
        node = TextNode("[boot](https://www.boot.dev)", TextType.TEXT)
        self.assertListEqual(
            [TextNode("boot", TextType.LINK, "https://www.boot.dev")],
            split_nodes_link([node]),
        )

    def test_no_links(self):
        node = TextNode("Just plain text", TextType.TEXT)
        self.assertListEqual([node], split_nodes_link([node]))

    def test_images_left_alone(self):
        node = TextNode("An ![image](https://example.com/a.png) here", TextType.TEXT)
        self.assertListEqual([node], split_nodes_link([node]))

    def test_link_and_image_together(self):
        node = TextNode(
            "![img](https://example.com/a.png) and [link](https://www.boot.dev)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("![img](https://example.com/a.png) and ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://www.boot.dev"),
            ],
            split_nodes_link([node]),
        )

    def test_images_then_links(self):
        node = TextNode(
            "![img](https://example.com/a.png) and [link](https://www.boot.dev)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("img", TextType.IMAGE, "https://example.com/a.png"),
                TextNode(" and ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://www.boot.dev"),
            ],
            split_nodes_link(split_nodes_image([node])),
        )

    def test_non_text_nodes_unchanged(self):
        nodes = [
            TextNode("already a link", TextType.LINK, "https://www.boot.dev"),
            TextNode("italic [x](https://www.boot.dev)", TextType.ITALIC),
        ]
        self.assertListEqual(nodes, split_nodes_link(nodes))


if __name__ == "__main__":
    unittest.main()
