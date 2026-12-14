# Publish a project's instructions

Cards: [Project](#candidate-project) · [Step](#candidate-step) · [StepVisitor](#candidate-stepvisitor) · [BillOfMaterials](#candidate-billofmaterials) · [ProjectVisitor](#candidate-projectvisitor) · [Editor](#candidate-editor) · [Formatter](#candidate-formatter) · [MarkdownFormatter](#candidate-markdownformatter) · [Illustrator](#candidate-illustrator) · [FigureNamer](#candidate-figurenamer) · [PublicationWriter](#candidate-publicationwriter)

These cards describe the delegated design: each step tells a visitor what kind of step it
is, instead of every visitor asking. The earlier version, which recorded the design with
type queries, is in this file's history.

## Design story

A project is a list of steps in build order: parts placed on the breadboard, notes and
stages. Publishing walks the steps once for each visitor. The editor turns each step into
a numbered instruction or a note in markdown, and adds a picture of the board so far
after every step, after every stage, or once at the end. A publication writer saves the
markdown and the pictures, so tests can capture output in memory.

It follows the Visitor pattern, with double dispatch: each step calls back the visitor's
method for its kind. Success is instructions and pictures that match the build order
exactly, with every part given a unique ID. The hardest part is deciding what each kind
of step produces without anyone having to ask what kind of step it is.

Themes: step order; part numbering; text and pictures; where output goes.

## Control centres

| Event | Received by | Control style | Rationale |
| --- | --- | --- | --- |
| A step is added | [Project](#candidate-project) | delegated | Project offers the step to the bill of materials; only a part responds. |
| A project is published (`make_book`, `welcome`) | [Project](#candidate-project) | delegated | Project only sequences the visit; each visitor decides what each step means for it. |
| A step reaches the editor | [Editor](#candidate-editor) | delegated | Editor offers the step to the formatter, the illustrator and itself; each handles only the kinds of step it cares about. |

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
| Offer each added step to the bill of materials, which only a part takes up | doing | [Step](#candidate-step) |
| Take a visitor through the steps, start to end | doing | [ProjectVisitor](#candidate-projectvisitor) |

## Candidate: Step

- Kind: role
- Stereotypes: information holder
- Purpose: A Step is one thing the builder does, in order; it knows its instruction and
  tells a visitor what kind of step it is.
- Port: breadboarder.core.project.Step (ABC)
- Players: Part and its subclasses (components, hosts such as Breadboard), Stage, Note

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Give its instruction text | knowing | — |
| Call back the visitor's method for its kind | doing | [StepVisitor](#candidate-stepvisitor) |

## Candidate: StepVisitor

- Kind: role
- Stereotypes: service provider
- Purpose: A StepVisitor is anything that does something with each kind of step; by
  default it does nothing, so each player handles only the kinds it cares about.
- Port: breadboarder.core.project.StepVisitor (ABC)
- Players: [BillOfMaterials](#candidate-billofmaterials), [MarkdownFormatter](#candidate-markdownformatter), NullFormatter, [Illustrator](#candidate-illustrator), [Editor](#candidate-editor)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Handle a part | doing | — |
| Handle a note | doing | — |
| Handle a stage | doing | — |

## Candidate: BillOfMaterials

- Kind: object
- Stereotypes: structurer
- Purpose: A BillOfMaterials is a structurer that groups parts by type and gives each a
  unique ID.
- Layer: domain
- Code: breadboarder.author.bom.BillOfMaterials
- Plays: [StepVisitor](#candidate-stepvisitor), handling parts

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Group parts by type | knowing | [Part](#candidate-step) |
| Give each part an ID numbered by its prefix | doing | [Part](#candidate-step) |

## Candidate: ProjectVisitor

- Kind: role
- Stereotypes: coordinator
- Purpose: A ProjectVisitor is anything that does something with a project, step by step.
- Port: breadboarder.author.visitor.ProjectVisitor (ABC)
- Players: [Editor](#candidate-editor)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Get ready, then be shown the project | doing | — |
| Take each step in turn | doing | — |
| Finish | doing | — |

## Candidate: Editor

- Kind: object
- Stereotypes: coordinator
- Purpose: An Editor is a coordinator that turns a project into a publication of text
  and pictures.
- Layer: application
- Code: breadboarder.publishing.editor.Editor
- Plays: [ProjectVisitor](#candidate-projectvisitor); [StepVisitor](#candidate-stepvisitor), handling stages
- Trust: inside

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Open the publication | doing | [PublicationWriter](#candidate-publicationwriter) |
| Offer each step to the formatter, the illustrator and itself | doing | [Step](#candidate-step) |
| Insert a picture after each step, at each stage, or at the end, as asked | deciding | — |
| Insert a numbered, captioned picture | doing | [FigureNamer](#candidate-figurenamer), [Illustrator](#candidate-illustrator), [Formatter](#candidate-formatter), [PublicationWriter](#candidate-publicationwriter) |

Contract:
- Conditions of use: the writer can be opened; `options` is one of the four constants.
- Aftereffect guarantees: after `end`, every requested picture has been written.

## Candidate: Formatter

- Kind: role
- Stereotypes: interfacer
- Purpose: A Formatter turns steps, images and page breaks into a document format.
- Port: breadboarder.publishing.formatters.Formatter (ABC)
- Players: [MarkdownFormatter](#candidate-markdownformatter), NullFormatter
- Plays: [StepVisitor](#candidate-stepvisitor)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Write a step, an image reference or a page break | doing | — |

## Candidate: MarkdownFormatter

- Kind: object
- Stereotypes: interfacer
- Purpose: A MarkdownFormatter is an interfacer that writes parts as numbered markdown
  instructions and notes as notes.
- Layer: adapter
- Code: breadboarder.publishing.formatters.MarkdownFormatter

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Write a part as the next numbered instruction | doing | [Step](#candidate-step), [PublicationWriter](#candidate-publicationwriter) |
| Write a note as a note | doing | [Step](#candidate-step), [PublicationWriter](#candidate-publicationwriter) |
| Write image references and page breaks | doing | [PublicationWriter](#candidate-publicationwriter) |

## Candidate: Illustrator

- Kind: object
- Stereotypes: service provider
- Purpose: An Illustrator is a service provider that collects the drawings of the parts
  placed so far into one SVG picture.
- Layer: application
- Code: breadboarder.author.illustrator.Illustrator
- Plays: [StepVisitor](#candidate-stepvisitor), handling parts

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Offer each step it is given to the step, which calls back only if it is a part | doing | [Step](#candidate-step) |
| Add the drawing of each part | doing | [Part](#candidate-step) |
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

- **Page breaks between stages.** `Stage` used to say it was a new page, but the
  formatter skipped stages before checking, so no page break was ever written for one.
  The new design keeps that behaviour. Should a stage start a new page?
- **The web editor** finds the parts to show with `isinstance(step, Part)`. As an
  interfacer it may ask; it could also use a small StepVisitor if more kinds appear.
