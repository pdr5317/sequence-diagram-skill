# sequencediagram.org DSL reference

Source: https://sequencediagram.org/instructions.html

## Title

```
title My Diagram Title
title <size:30><color:#violet>Large Title</color></size>
```

## Participants

```
participant Name
participant "Display Name" as alias      # quotes REQUIRED when using `as`
rparticipant "Rounded" as R
actor "User" as U
boundary "UI" as B
control "Ctrl" as C
database "DB" as D
entity "Entity" as E
image data:image/png;base64,... name
bottomparticipants                        # repeat participant boxes at bottom
```

Icon participants:

```
materialdesignicons [UNICODE] name
fontawesome6solid [UNICODE] "name" as alias #color
```

## Messages

```
A->B: sync request
A<--B: sync response (dashed)
A->>B: async request
A<<--B: async response (dashed)
A-xB: failure
A--xB: dashed failure
A->A: self message
[->A: incoming from outside
A->]: outgoing to outside
A->(5)B: non-instantaneous, 5-unit slant
A<-[#red;3]>B: styled (color; width)
```

## Activation

```
activate A
deactivate A
deactivateafter A
autoactivation on
autoactivation off
activecolor #red
activecolor A #blue
```

## Notes and boxes

```
note over A: text
note over A,B: spanning text
note left of A: text
note right of A: text
box over A: text
abox over A: angular box
rbox over A: rounded box
aboxleft over A,B: angular left
aboxright over A,B: angular right
note over A #fill #border;width;dashed: styled
```

## Fragments

```
alt condition
  A->B: x
else other
  A->B: y
end

opt condition ... end
loop condition ... end
par ... else ... end
group label ... end
ref over A,B: description
frame Title ... end

expandable- collapsed by default
  A->B: hidden until expanded
end
expandable+ expanded by default
  A->B: shown
end
```

Fragment keywords: `alt opt loop par break critical ref seq strict neg
ignore consider assert region group`

## Create / destroy

```
A->*B: create with message
create C
destroy C
destroyafter C
destroysilent C
```

## Layout

```
==divider text==
space
space 3
space -4
entryspacing 0.5
participantspacing 50
participantspacing equal
linear / linear off
parallel / parallel off
```

## Participant groups

```
participantgroup #lightblue **Backend**
  participant "API" as A
  participant "Worker" as W
end
```

Groups nest.

## Numbering

```
autonumber
autonumber 10
autonumber off
```

## Text markup

```
**bold**            //italic//         --small--
++big++             ""monospace""      ~~strikethrough~~
<color:#red>text</color>
<size:20>text</size>
<align:left|center|right>text</align>
<position:left|center|right>text</position>
<stroke:2:#000>text</stroke>
<background:#ff0>text</background>
<difference><color:#white>inverted</color></difference>
<wordwrap:20>wraps at 20 chars</wordwrap>
<sub>sub</sub>      <sup>sup</sup>
\n                  line break
<link:https://example.com>link text</link>
```

## Styles

Inline element style: `#fillcolor #bordercolor;width;solid|dashed`
(width 0-9.9)

```
style myStyle #eee #333;2,**bold**
note over A##myStyle: uses named style

participantstyle #color,//italic//
notestyle #color,<wordwrap:25>
messagestyle #color;2,**bold**
dividerstyle <color:#yellow>
boxstyle <color:#red>
aboxstyle ++<color:#gray>
rboxstyle ;2,styling
lifelinestyle #color;1;dashed
lifelinestyle A #color
```

## Fonts

```
fontfamily mono
fontfamily sans-serif
fontfamily "Font Name"
```

## Comments

```
// comment
# comment
```
