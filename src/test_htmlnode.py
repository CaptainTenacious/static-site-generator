import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode


class TestHTMLNode(unittest.TestCase):
    def test_props_to_html_multiple(self):
        node = HTMLNode(
            "a",
            "Click me",
            props={"href": "https://www.google.com", "target": "_blank"},
        )
        self.assertEqual(
            node.props_to_html(),
            ' href="https://www.google.com" target="_blank"',
        )

    def test_props_to_html_single(self):
        node = HTMLNode("p", "Hello", props={"class": "intro"})
        self.assertEqual(node.props_to_html(), ' class="intro"')

    def test_props_to_html_none(self):
        node = HTMLNode("p", "Hello")
        self.assertEqual(node.props_to_html(), "")

    def test_props_to_html_empty_dict(self):
        node = HTMLNode("p", "Hello", props={})
        self.assertEqual(node.props_to_html(), "")

    def test_defaults_are_none(self):
        node = HTMLNode()
        self.assertIsNone(node.tag)
        self.assertIsNone(node.value)
        self.assertIsNone(node.children)
        self.assertIsNone(node.props)

    def test_values(self):
        child = HTMLNode("b", "bold")
        node = HTMLNode("div", None, [child], {"id": "main"})
        self.assertEqual(node.tag, "div")
        self.assertIsNone(node.value)
        self.assertEqual(node.children, [child])
        self.assertEqual(node.props, {"id": "main"})

    def test_to_html_not_implemented(self):
        node = HTMLNode("p", "Hello")
        with self.assertRaises(NotImplementedError):
            node.to_html()

    def test_repr(self):
        node = HTMLNode("p", "What a strange world", None, {"class": "primary"})
        self.assertEqual(
            repr(node),
            "HTMLNode(p, What a strange world, children: None, {'class': 'primary'})",
        )


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_a_with_props(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
        self.assertEqual(
            node.to_html(),
            '<a href="https://www.google.com">Click me!</a>',
        )

    def test_leaf_to_html_multiple_props(self):
        node = LeafNode(
            "a",
            "Click me!",
            {"href": "https://www.google.com", "target": "_blank"},
        )
        self.assertEqual(
            node.to_html(),
            '<a href="https://www.google.com" target="_blank">Click me!</a>',
        )

    def test_leaf_to_html_no_tag(self):
        node = LeafNode(None, "Just some raw text")
        self.assertEqual(node.to_html(), "Just some raw text")

    def test_leaf_to_html_empty_string_value(self):
        node = LeafNode("p", "")
        self.assertEqual(node.to_html(), "<p></p>")

    def test_leaf_to_html_no_value_raises(self):
        node = LeafNode("p", None)
        with self.assertRaises(ValueError):
            node.to_html()

    def test_leaf_has_no_children(self):
        node = LeafNode("b", "bold")
        self.assertIsNone(node.children)

    def test_leaf_repr(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
        self.assertEqual(
            repr(node),
            "LeafNode(a, Click me!, {'href': 'https://www.google.com'})",
        )


class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_multiple_children(self):
        node = ParentNode(
            "p",
            [
                LeafNode("b", "Bold text"),
                LeafNode(None, "Normal text"),
                LeafNode("i", "italic text"),
                LeafNode(None, "Normal text"),
            ],
        )
        self.assertEqual(
            node.to_html(),
            "<p><b>Bold text</b>Normal text<i>italic text</i>Normal text</p>",
        )

    def test_to_html_only_raw_text_children(self):
        node = ParentNode("p", [LeafNode(None, "Hello, "), LeafNode(None, "world!")])
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_to_html_mixed_leaf_and_parent_children(self):
        node = ParentNode(
            "div",
            [
                LeafNode("h1", "Title"),
                ParentNode("p", [LeafNode(None, "Some "), LeafNode("b", "bold")]),
                LeafNode(None, "tail"),
            ],
        )
        self.assertEqual(
            node.to_html(),
            "<div><h1>Title</h1><p>Some <b>bold</b></p>tail</div>",
        )

    def test_to_html_multiple_nested_parents(self):
        node = ParentNode(
            "ul",
            [
                ParentNode("li", [LeafNode(None, "one")]),
                ParentNode("li", [LeafNode(None, "two")]),
                ParentNode("li", [LeafNode(None, "three")]),
            ],
        )
        self.assertEqual(
            node.to_html(),
            "<ul><li>one</li><li>two</li><li>three</li></ul>",
        )

    def test_to_html_deep_nesting(self):
        node = ParentNode(
            "div",
            [ParentNode("section", [ParentNode("article", [ParentNode("p", [LeafNode("i", "deep")])])])],
        )
        self.assertEqual(
            node.to_html(),
            "<div><section><article><p><i>deep</i></p></article></section></div>",
        )

    def test_to_html_with_props(self):
        node = ParentNode(
            "div",
            [LeafNode("span", "child")],
            {"class": "container", "id": "main"},
        )
        self.assertEqual(
            node.to_html(),
            '<div class="container" id="main"><span>child</span></div>',
        )

    def test_to_html_props_on_every_level(self):
        node = ParentNode(
            "div",
            [
                ParentNode(
                    "p",
                    [LeafNode("a", "link", {"href": "https://www.boot.dev"})],
                    {"class": "text"},
                )
            ],
            {"id": "root"},
        )
        self.assertEqual(
            node.to_html(),
            '<div id="root"><p class="text"><a href="https://www.boot.dev">link</a></p></div>',
        )

    def test_to_html_empty_children_list(self):
        node = ParentNode("div", [])
        self.assertEqual(node.to_html(), "<div></div>")

    def test_to_html_no_tag_raises(self):
        node = ParentNode(None, [LeafNode("b", "bold")])
        with self.assertRaises(ValueError):
            node.to_html()

    def test_to_html_no_children_raises(self):
        node = ParentNode("div", None)
        with self.assertRaises(ValueError):
            node.to_html()

    def test_error_messages_differ(self):
        with self.assertRaises(ValueError) as no_tag:
            ParentNode(None, [LeafNode("b", "bold")]).to_html()
        with self.assertRaises(ValueError) as no_children:
            ParentNode("div", None).to_html()
        self.assertNotEqual(str(no_tag.exception), str(no_children.exception))

    def test_to_html_nested_child_missing_tag_raises(self):
        node = ParentNode("div", [ParentNode(None, [LeafNode("b", "bold")])])
        with self.assertRaises(ValueError):
            node.to_html()

    def test_to_html_leaf_child_missing_value_raises(self):
        node = ParentNode("div", [LeafNode("b", None)])
        with self.assertRaises(ValueError):
            node.to_html()

    def test_parent_has_no_value(self):
        node = ParentNode("div", [LeafNode("b", "bold")])
        self.assertIsNone(node.value)

    def test_to_html_does_not_mutate_children(self):
        children = [LeafNode("b", "bold")]
        node = ParentNode("div", children)
        node.to_html()
        node.to_html()
        self.assertIs(node.children, children)
        self.assertEqual(len(children), 1)
        self.assertEqual(node.to_html(), "<div><b>bold</b></div>")


if __name__ == "__main__":
    unittest.main()
