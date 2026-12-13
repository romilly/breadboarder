# Publish a project's instructions

Cards: [Project](#candidate-project) · [Step](#candidate-step) · [BillOfMaterials](#candidate-billofmaterials) · [ProjectVisitor](#candidate-projectvisitor) · [Editor](#candidate-editor) · [Formatter](#candidate-formatter) · [MarkdownFormatter](#candidate-markdownformatter) · [Illustrator](#candidate-illustrator) · [FigureNamer](#candidate-figurenamer) · [PublicationWriter](#candidate-publicationwriter)

These cards describe the design as it is (December 2026), not a proposal. Changes worth
considering are under "Hot spots and open questions".

## Design story

A project is a list of steps in build order: parts placed on the breadboard, notes,
stages and page breaks. Publishing walks the steps once for each visitor. The editor
turns each step into a numbered instruction or a note in markdown, and adds a picture of
the board so far after every step, after every stage, or once at the end. A publication
writer saves the markdown and the pictures, so tests can capture output in memory.

It follows the Visitor pattern. Success is instructions and pictures that match the build
order exactly, with every part given a unique ID. The hardest part is deciding what each
kind of step produces without every visitor having to ask what kind of step it has.

Themes: step order; part numbering; text and pictures; where output goes.

## Control centres

| Event | Received by | Control style | Rationale |
| --- | --- | --- | --- |
| A step is added | [Project](#candidate-project) | centralised | Project asks each step whether it is a part, and if so gives it to the bill of materials. |
| A project is published (`make_book`, `welcome`) | [Project](#candidate-project) | delegated | Project only sequences the visit; each visitor decides what each step means for it. |
| A step reaches the editor | [Editor](#candidate-editor) | delegated | Editor passes the step on to the formatter and the illustrator, and decides only when to insert a picture. |
| A step reaches the formatter or illustrator | [MarkdownFormatter](#candidate-markdownformatter), [Illustrator](#candidate-illustrator) | centralised | Each asks the step what kind it is (`is_stage`, `is_new_page`, `is_note`, `is_part`) and branches on the answers. |

## Candidate: Project

- Kind: object
- Stereotypes: structurer, coordinator
- Purpose: A Project is a structurer that keeps the steps of a build in order and takes
  visitors through them.
- Layer: domain
- Code: breadboarder.core.project.Project
- Trust: inside

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Keep the steps in build order | knowing | — |
| Decide which added steps are parts | deciding | [Step](#candidate-step) |
| Have each part numbered | doing | [BillOfMaterials](#candidate-billofmaterials) |
| Take a visitor through the steps, start to end | doing | [ProjectVisitor](#candidate-projectvisitor) |

## Candidate: Step

- Kind: role
- Stereotypes: information holder
- Purpose: A Step is one thing the builder does, in order; it knows its instruction and
  what kind of step it is.
- Port: breadboarder.core.project.Step (not a working ABC: see hot spots)
- Players: Part and its subclasses (components, hosts such as Breadboard), Stage, Note

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Give its instruction text | knowing | — |
| Say whether it is a part, stage, note or page break | knowing | — |

## Candidate: BillOfMaterials

- Kind: object
- Stereotypes: structurer
- Purpose: A BillOfMaterials is a structurer that groups parts by type and gives each a
  unique ID.
- Layer: domain
- Code: breadboarder.author.bom.BillOfMaterials

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Group parts by type | knowing | Part |
| Give each part an ID numbered by its prefix | doing | Part |

## Candidate: ProjectVisitor

- Kind: role
- Stereotypes: coordinator
- Purpose: A ProjectVisitor is anything that does something with a project, step by step.
- Port: breadboarder.author.visitor.ProjectVisitor (not a working ABC: see hot spots)
- Players: [Editor](#candidate-editor)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Get ready, then be shown the project | doing | — |
| Take each step in turn | doing | — |
| Finish | doing | — |

## Candidate: Editor

- Kind: object
- Stereotypes: coordinator, controller
- Purpose: An Editor is a coordinator that turns a project into a publication of text
  and pictures, and decides where the pictures go.
- Layer: application
- Code: breadboarder.publishing.editor.Editor
- Trust: inside

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Open the publication | doing | [PublicationWriter](#candidate-publicationwriter) |
| Pass each step to the text and picture makers | doing | [Formatter](#candidate-formatter), [Illustrator](#candidate-illustrator) |
| Decide when to insert a picture (each step, each stage, or at the end) | deciding | [Step](#candidate-step) |
| Insert a numbered, captioned picture | doing | [FigureNamer](#candidate-figurenamer), [Illustrator](#candidate-illustrator), [Formatter](#candidate-formatter), [PublicationWriter](#candidate-publicationwriter) |

Contract:
- Conditions of use: the writer can be opened; `options` is one of the four constants.
- Aftereffect guarantees: after `end`, every requested picture has been written.

## Candidate: Formatter

- Kind: role
- Stereotypes: interfacer
- Purpose: A Formatter turns steps, images and page breaks into a document format.
- Port: breadboarder.publishing.formatters.Formatter (not a working ABC: see hot spots)
- Players: [MarkdownFormatter](#candidate-markdownformatter), NullFormatter

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Write a step, an image reference or a page break | doing | — |

## Candidate: MarkdownFormatter

- Kind: object
- Stereotypes: interfacer, controller
- Purpose: A MarkdownFormatter is an interfacer that writes steps as numbered markdown
  instructions and notes.
- Layer: adapter
- Code: breadboarder.publishing.formatters.MarkdownFormatter

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Decide how to write each kind of step | deciding | [Step](#candidate-step) |
| Number the instructions | knowing | — |
| Write text, image references and page breaks | doing | [PublicationWriter](#candidate-publicationwriter) |

## Candidate: Illustrator

- Kind: object
- Stereotypes: service provider
- Purpose: An Illustrator is a service provider that collects the drawings of the parts
  placed so far into one SVG picture.
- Layer: application
- Code: breadboarder.author.illustrator.Illustrator

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Add the drawing of each part step | doing | [Step](#candidate-step), Part |
| Give the picture so far as SVG | knowing | — |

## Candidate: FigureNamer

- Kind: role
- Stereotypes: service provider
- Purpose: A FigureNamer numbers figures and gives each its caption and file paths.
- Port: breadboarder.publishing.figure_namer.FigureNamer (ABC)
- Players: DefaultFigureNamer

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Move on to the next figure | doing | — |
| Give the current figure's caption, SVG path and PNG path | knowing | — |

## Candidate: PublicationWriter

- Kind: role
- Stereotypes: interfacer
- Purpose: A PublicationWriter is the system's view of where a publication is stored; it
  writes the document and image files and converts SVG to PNG.
- Port: breadboarder.author.pubwriters.PublicationWriter (ABC)
- Players: FileBasedPublicationWriter (files, Inkscape), MockPublicationWriter (tests)
- Trust: border

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Open and close the publication | doing | — |
| Write text to the document or to a named file | doing | — |
| Convert an SVG picture to PNG | doing | — |

## Hot spots and open questions

- **Type queries instead of dispatch.** Project, MarkdownFormatter, Illustrator and
  Editor all ask steps what kind they are. With double dispatch (each step calls
  `visitor.visit_part(self)`, `visit_note(self)` and so on), each visitor would just
  implement what it does for each kind, and the `is_...` methods could go. That would
  move these control centres from centralised to delegated.
- **Python 2 metaclass syntax.** `Step`, `Part`, `Component`, `ProjectVisitor`,
  `Formatter` and `Host` declare `__metaclass__ = ABCMeta`, which Python 3
  ignores. Their `@abstractmethod`s aren't enforced. (`Part` is abstract anyway, because
  it inherits from the svg package's `Drawable`.) Declaring them as `class Step(ABC)`
  would make the roles real.
- **Untested path.** In the traced test run the Illustrator was given only notes, never
  a part, so no test makes it draw a component.
