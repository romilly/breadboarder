# Place parts on hosts

Cards: [Host](#candidate-host) · [ConnectionPoint](#candidate-connectionpoint) · [Port](#candidate-port) · [PicoPin](#candidate-picopin) · [SocketGroup](#candidate-socketgroup) · [Wire](#candidate-wire) · [TwoPinComponent](#candidate-twopincomponent) · [Resistor](#candidate-resistor) · [Body](#candidate-body) · [web_glue](#candidate-web_glue)

These cards describe the delegated design: hosts answer questions about their ports,
ports say what wire end they take, and each body is made with its own markings. The
earlier version, which recorded the design before these changes, is in this file's
history.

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
| A two-pin component is created | [TwoPinComponent](#candidate-twopincomponent) | delegated | Each subclass makes its body with its own markings; TwoPinComponent draws the legs and places the body. |
| A wire describes itself | [Wire](#candidate-wire) | delegated | Each port says what wire end it takes. |
| A part is dragged in the editor | [web_glue](#candidate-web_glue) | delegated | The editor asks hosts for their ports, whether a port exists, which is nearest a point, and how much to change their last `move_to`. |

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
| Keep its ports by name, and say whether it has one | knowing | [Port](#candidate-port) |
| Find its port nearest a point, within a limit | knowing | [Port](#candidate-port) |
| Describe where one of its ports is | knowing | [Port](#candidate-port) |
| Tell a step visitor it is a part | doing | StepVisitor |

## Candidate: ConnectionPoint

- Kind: role
- Stereotypes: information holder
- Purpose: A ConnectionPoint is somewhere a component's leg or a wire can connect: it
  knows where it is, how to describe that, and what wire end it takes.
- Port: breadboarder.core.port.ConnectionPoint (ABC)
- Players: [Port](#candidate-port), [PicoPin](#candidate-picopin)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Give its location on the page | knowing | — |
| Describe where it is, and itself | knowing | — |
| Say what end a wire needs to connect to it, and whether that is a croc clip | knowing | — |

## Candidate: Port

- Kind: object
- Stereotypes: information holder
- Purpose: A Port is an information holder that knows its host, name, type and label,
  and where it is.
- Layer: domain
- Code: breadboarder.core.port.Port
- Plays: [ConnectionPoint](#candidate-connectionpoint)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Know its host, name, type (socket, pin or pad) and label | knowing | — |
| Give its location on the page | knowing | [Host](#candidate-host) |
| Describe where it is | knowing | [Host](#candidate-host) |
| Say what end a wire needs to connect to it, and whether that is a croc clip | knowing | — |

## Candidate: PicoPin

- Kind: object
- Stereotypes: information holder
- Purpose: A PicoPin is a Pico pin where it sits in a breadboard socket; wires connect
  to it as if it were the socket.
- Layer: domain
- Code: breadboarder.core.pico.PicoPin
- Plays: [ConnectionPoint](#candidate-connectionpoint)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Give the location of its socket | knowing | [Port](#candidate-port) |
| Describe where it is, with the Pico's pin label | knowing | [Port](#candidate-port), Pico |
| Say what wire end it takes, as its socket does | knowing | [Port](#candidate-port) |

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
| Draw a line between its two ports | doing | [ConnectionPoint](#candidate-connectionpoint) |
| Be a croc-clip lead if either port takes a croc clip | knowing | [ConnectionPoint](#candidate-connectionpoint) |
| Describe its ends by what each port takes | knowing | [ConnectionPoint](#candidate-connectionpoint) |
| Say where to connect it | knowing | [ConnectionPoint](#candidate-connectionpoint) |
| Tell a step visitor it is a part | doing | StepVisitor |

## Candidate: TwoPinComponent

- Kind: object
- Stereotypes: service provider
- Purpose: A TwoPinComponent draws a component with two legs and a body between two
  ports, and says where to connect it.
- Layer: domain
- Code: breadboarder.core.components.TwoPinComponent (abstract; Diode, Crystal, LED,
  DiskCapacitor, Resistor)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| Draw legs from each port to the body, rotated to match | doing | [ConnectionPoint](#candidate-connectionpoint), [Body](#candidate-body) |
| Have the body show its text | doing | [Body](#candidate-body) |
| Say where to connect it | knowing | [ConnectionPoint](#candidate-connectionpoint) |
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
| Make its body with those bands | doing | [Body](#candidate-body) |
| Be drawn and described as a two-pin component | doing | [ConnectionPoint](#candidate-connectionpoint), [Body](#candidate-body), StepVisitor |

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
| Show the colour bands it is given (RectangularBody only) | doing | — |

## Candidate: web_glue

- Kind: module
- Stereotypes: interfacer
- Purpose: web_glue is the interfacer between the browser editor and breadboarder: it
  runs DSL code, draws it, and rewrites the code when a part is dragged or added.
- Layer: adapter
- Code: web/glue.py (functions; the tracer can't see them)

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| List every host's ports and where they are | knowing | [Host](#candidate-host), [Port](#candidate-port) |
| Snap a dragged leg to the port the host says is nearest | doing | [Host](#candidate-host) |
| Check that a port name is one the host has | knowing | [Host](#candidate-host) |
| Ask a host how much to change its last `move_to` to move it by the drag | doing | [Host](#candidate-host) |
| Rewrite the code for a dragged or added part | doing | — |

## Hot spots and open questions

None open.
