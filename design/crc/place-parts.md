# Place parts on hosts

Cards: [Host](#candidate-host) · [Port](#candidate-port) · [PicoPin](#candidate-picopin) · [SocketGroup](#candidate-socketgroup) · [Wire](#candidate-wire) · [TwoPinComponent](#candidate-twopincomponent) · [Resistor](#candidate-resistor) · [Body](#candidate-body) · [web_glue](#candidate-web_glue)

These cards describe the design as it is (December 2026). Changes worth considering are
under "Hot spots and open questions".

## Design story

Hosts (breadboards, boards such as the Pico Explorer, adapters such as the CP2102) own
named ports: sockets, pins and pads at fixed places on their body. Components (wires,
resistors, LEDs, chips) are placed by naming the ports their legs go into; each draws
itself between those ports and writes an instruction saying where it goes. The web
editor lets the user drag parts, snapping each leg to the nearest port, and rewrites the
DSL code to match.

Similar: a hardware netlist with drawing attached. Success is drawings and instructions
that agree, and dragging that always lands on real ports. The hardest part is keeping
knowledge about ports with the hosts and ports, as the editor, wires and two-pin
components all need it.

Themes: ports and where they are; how a part draws itself; wire ends; editing by drag.

## Control centres

| Event | Received by | Control style | Rationale |
| --- | --- | --- | --- |
| A host is created | [Host](#candidate-host) | delegated | Each host lays out its own body; socket groups make and register the ports. |
| A two-pin component is created | [TwoPinComponent](#candidate-twopincomponent) | centralised | It draws legs, body, text and (through a hook its subclasses override) bands, telling the body what to add. |
| A wire describes itself | [Wire](#candidate-wire) | centralised | It asks each port its type and maps the answer to a wire end. |
| A part is dragged in the editor | [web_glue](#candidate-web_glue) | centralised | The editor reads each host's private port table, searches it for the nearest port, and edits the host's transformations. |

## Candidate: Host

- Kind: object
- Stereotypes: structurer
- Purpose: A Host is a structurer that owns named ports at fixed places on its body and
  describes where they are.
- Layer: domain
- Code: breadboarder.core.host.Host (abstract; Breadboard, Explorer, CP2102 and others)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Lay out its body and ports, creating socket groups | doing | — |
| Keep its ports by name | knowing | [Port](#candidate-port) |
| Describe where one of its ports is | knowing | [Port](#candidate-port) |
| Tell a step visitor it is a part | doing | StepVisitor |

## Candidate: Port

- Kind: object
- Stereotypes: information holder
- Purpose: A Port is an information holder that knows its host, name, type and label,
  and where it is.
- Layer: domain
- Code: breadboarder.core.port.Port

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Know its host, name, type (socket, pin or pad) and label | knowing | — |
| Give its location on the page | knowing | [Host](#candidate-host) |
| Describe where it is | knowing | [Host](#candidate-host) |

## Candidate: PicoPin

- Kind: object
- Stereotypes: information holder
- Purpose: A PicoPin is a Pico pin where it sits in a breadboard socket; wires connect
  to it as if it were the socket.
- Layer: domain
- Code: breadboarder.core.pico.PicoPin (stands in for a Port by duck typing)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Give the location of its socket | knowing | [Port](#candidate-port) |
| Describe where it is, with the Pico's pin label | knowing | [Port](#candidate-port), Pico |

## Candidate: SocketGroup

- Kind: object
- Stereotypes: service provider
- Purpose: A SocketGroup is a service provider that lays out a grid of sockets and
  registers a port for each with its host.
- Layer: domain
- Code: breadboarder.core.port.SocketGroup

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Draw a grid of sockets, creating a port for each | doing | — |
| Register each port with the host | doing | [Host](#candidate-host) |

## Candidate: Wire

- Kind: object
- Stereotypes: information holder, service provider
- Purpose: A Wire joins two ports and knows what kind of lead it is.
- Layer: domain
- Code: breadboarder.core.components.Wire

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Draw a line between its two ports | doing | [Port](#candidate-port), [PicoPin](#candidate-picopin) |
| Decide whether it is a croc-clip lead, from its ports' types | deciding | [Port](#candidate-port) |
| Work out the gender of each end, from its ports' types | deciding | [Port](#candidate-port) |
| Say where to connect it | knowing | [Port](#candidate-port), [PicoPin](#candidate-picopin) |
| Tell a step visitor it is a part | doing | StepVisitor |

## Candidate: TwoPinComponent

- Kind: object
- Stereotypes: service provider, controller
- Purpose: A TwoPinComponent draws a component with two legs and a body between two
  ports, and says where to connect it.
- Layer: domain
- Code: breadboarder.core.components.TwoPinComponent (abstract; Diode, Crystal, LED,
  DiskCapacitor, Resistor)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Draw legs from each port to the body, rotated to match | doing | [Port](#candidate-port), [Body](#candidate-body) |
| Have the body show its text and, through a hook, its bands | deciding | [Body](#candidate-body) |
| Say where to connect it | knowing | [Port](#candidate-port) |
| Tell a step visitor it is a part | doing | StepVisitor |

## Candidate: Resistor

- Kind: object
- Stereotypes: information holder
- Purpose: A Resistor knows its resistance and tolerance, and the colour bands they
  give.
- Layer: domain
- Code: breadboarder.core.components.Resistor

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Work out its colour bands | doing | ColorCode |
| Have the body draw them | doing | [Body](#candidate-body) |
| Be drawn and described as a two-pin component | doing | [Port](#candidate-port), [Body](#candidate-body), StepVisitor |

## Candidate: Body

- Kind: role
- Stereotypes: service provider
- Purpose: A Body is the drawn body of a two-pin component; it knows its centre and
  where the legs meet it.
- Port: breadboarder.core.components.Body (ABC)
- Players: RectangularBody, LedBody, CapacitorBody

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Give its centre and connection point | knowing | — |
| Show text | doing | — |
| Show colour bands (RectangularBody only) | doing | — |

## Candidate: web_glue

- Kind: module
- Stereotypes: interfacer
- Purpose: web_glue is the interfacer between the browser editor and breadboarder: it
  runs DSL code, draws it, and rewrites the code when a part is dragged or added.
- Layer: adapter
- Code: web/glue.py (functions; the tracer can't see them)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| List every host's ports and where they are, from the private `_ports` table | knowing | [Host](#candidate-host), [Port](#candidate-port) |
| Find the port nearest a point, by searching a host's `_ports` | deciding | [Host](#candidate-host), [Port](#candidate-port) |
| Check a port name, by looking in `_ports` | knowing | [Host](#candidate-host) |
| Work out how to change a host's last `move_to`, by editing its transformations | doing | [Host](#candidate-host) |
| Rewrite the code for a dragged or added part | doing | — |

## Hot spots and open questions

- **The editor does the host's work.** web_glue reads `Host._ports` in four places
  (though Host already offers `ports()`, `port_names()` and `[]`) and searches it for the
  nearest port. Host could answer `has_port(name)` and `nearest_port(point, limit)`
  itself.
- **Wires ask ports their type.** Wire maps each port's type string to a wire end and
  checks for `'pad'`. A port could say what wire end it takes. PicoPin copies its
  socket's type, so it would need to answer too.
- **TwoPinComponent's band hook.** The constructor calls `add_bands(body)`, which
  Diode and Resistor override and the rest inherit as a do-nothing hook (marked "TODO:
  remove this smell"), and its `svg_id` parameter is unused ("TODO: remove svg_id").
  Bands are part of a body's appearance: a body could be made with its bands.
- **Editing transformations.** web_glue changes `host.transformations`, which belong to
  the svg package's `Drawable`. A fix belongs in svg, not here.
- **PicoPin plays Port by duck typing.** Nothing says what a port must provide.
- **Untested path.** No test adds a Resistor to a project, so its step-visitor call never
  runs in the tests.
