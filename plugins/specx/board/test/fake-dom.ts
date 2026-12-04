/** A minimal DOM node. Setting innerHTML throws, so a test fails if the page uses it (BOARD-R30). */
export class FakeNode {
  public className = "";
  public tabIndex = -1;
  public href = "";
  public target = "";
  public rel = "";
  public readonly children: FakeNode[] = [];
  public readonly dataset: Record<string, string> = {};
  public readonly attributes: Record<string, string> = {};
  public readonly style = new FakeStyle();
  private text = "";

  constructor(public readonly tagName: string) {}

  get textContent(): string {
    return this.text + this.children.map((child) => child.textContent).join("");
  }

  set textContent(value: string) {
    this.text = value;
    if (value === "") this.children.length = 0;
  }

  set innerHTML(_value: string) {
    throw new Error("innerHTML must not be used");
  }

  appendChild(child: FakeNode): FakeNode {
    this.children.push(child);
    return child;
  }

  setAttribute(name: string, value: string): void {
    this.attributes[name] = value;
  }

  remove(): void {}
}

class FakeStyle {
  [name: string]: unknown;
  setProperty(name: string, value: string): void {
    this[name] = value;
  }
}

/** The document object that the page code reads. */
export const fakeDocument = {
  createElement(tag: string): FakeNode {
    return new FakeNode(tag);
  },
  createTextNode(text: string): FakeNode {
    const node = new FakeNode("#text");
    node.textContent = text;
    return node;
  },
};
