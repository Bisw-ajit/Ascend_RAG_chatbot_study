# Component Diagram & Data Flow

## 🎯 Component Hierarchy

```
                        Home (page.tsx)
                              │
                        ChatContainer
                              │
                    ┌─────────┴─────────┐
                    │                   │
                ChatArea            Sidebar        FloatingAssistant
                    │                   │                 │
        ┌───────────┼───────────┐       │            (Floating)
        │           │           │       │
     Header     Messages    InputBar    │
                    │                   │
        ┌───────────┼──────────┐        │
        │           │          │        │
     Bubble      Bubble   ImagePreview  │
   (User)    (Assistant)             │
                                      │
                    ┌─────────────────┴──────────┐
                    │                            │
                SidebarHeader              ToolsSection
                    │                            │
             (Dropdown)                    (3 Tools)
                                                │
                    ┌──────────────────────────┴────────┐
                    │                                   │
              ShareButton                        ChatHistory
                                                      │
                    ┌────────────────────────────────┐
                    │        │        │              │
                  Today   Yesterday  Prev 7 Days   Items
```

## 📊 Data Flow

### Message Flow
```
┌─────────────────────────────────────────────────────────┐
│ User Action: Type and send message                       │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│ InputBar: Captures input, calls onSendMessage callback   │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│ ChatArea: Updates messages state with new message        │
│ messages.push({ type: 'user', content: text, ... })     │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│ ChatArea: Re-renders with updated messages array        │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│ AnimatePresence: Triggers animation on new message      │
│ - initial: opacity 0, y: 10                             │
│ - animate: opacity 1, y: 0                              │
│ - transition: 0.3s delay                                │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│ MessageBubble: Renders message with animation applied   │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│ Simulated Response: 500ms delay                         │
│ - Creates assistant message                             │
│ - Adds to state                                          │
│ - Triggers animation sequence                           │
└─────────────────────────────────────────────────────────┘
```

### UI Interaction Flow
```
User Interaction
        │
        ├─→ Click Message Input
        │   └─→ Focus input field
        │
        ├─→ Type Message
        │   └─→ Update input state
        │
        ├─→ Click Send / Press Enter
        │   └─→ Call onSendMessage
        │       └─→ Update messages state
        │           └─→ Component re-renders
        │
        ├─→ Hover Card in Gallery
        │   └─→ Scale 1.05x transform
        │       └─→ Box shadow increase
        │
        ├─→ Click Version Dropdown
        │   └─→ Toggle isOpen state
        │       └─→ Render menu items
        │           └─→ Chevron rotates 180°
        │
        └─→ Hover Sidebar Items
            └─→ Background color change
                └─→ Translate X +4px
```

## 🎨 State Management

### ChatArea State
```typescript
type ChatAreaState = {
  messages: Message[]  // Array of all messages
}

type Message = {
  id: string
  type: 'user' | 'assistant'
  content: string
  timestamp: string
  hasAudio?: boolean
  hasImage?: boolean
}

// Flow:
1. Initial state: [demo messages]
2. User sends: setMessages([...prev, newMessage])
3. Auto-response: setTimeout(() => setMessages(...), 500)
```

### SidebarHeader State
```typescript
type SidebarHeaderState = {
  isOpen: boolean  // Dropdown open/close
}

// Flow:
1. Initial: false
2. Click button: setIsOpen(!isOpen)
3. Render menu: isOpen && <Menu />
```

### InputBar State
```typescript
type InputBarState = {
  input: string  // Current input text
}

// Flow:
1. User types: setInput(e.target.value)
2. Click send: onSendMessage(input)
3. Clear input: setInput('')
```

## 🎭 Animation Flow

### Message Entrance Animation
```
┌────────────────────────────────────┐
│ Message created in state           │
└────────────────────────────────────┘
                 │
                 ↓
┌────────────────────────────────────┐
│ Framer Motion initial state:       │
│ opacity: 0                         │
│ y: 10px                            │
└────────────────────────────────────┘
                 │
                 ↓
┌────────────────────────────────────┐
│ Animate to final state:            │
│ opacity: 1                         │
│ y: 0px                             │
│ duration: 0.3s                     │
│ transition: ease-out               │
└────────────────────────────────────┘
                 │
                 ↓
┌────────────────────────────────────┐
│ Message visible with animation     │
│ + staggered delay by index         │
└────────────────────────────────────┘
```

### Card Hover Animation
```
Normal State          →        Hover State
┌──────────────┐               ┌──────────────┐
│              │               │              │
│   Card (1x)  │  ──────────→  │ Card (1.05x) │
│ shadow-card  │               │ shadow-lg    │
│              │               │              │
└──────────────┘               └──────────────┘
```

### Floating Assistant Animation
```
Position Y over time:
        0px ─── Initial position
         │
      -10px ─── Floating up
         │
      -20px ─── Peak height
         │
      -10px ─── Coming back down
         │
        0px ─── Back to start
         │
      Repeat every 3 seconds
```

## 📐 Component Sizes & Layout

### ChatContainer
```
┌─────────────────────────────────────────┐
│ ChatContainer                           │
│ max-w-7xl (80rem) h-[90vh]            │
│ rounded-[32px] glass-effect            │
│                                        │
│  ┌────────────────┬──────────────────┐ │
│  │   ChatArea     │    Sidebar       │ │
│  │   70% width    │   30% width      │ │
│  │  flex: 1       │  w-[30%]         │ │
│  │                │                  │ │
│  │ ┌────────────┐ │ ┌──────────────┐ │ │
│  │ │ Header     │ │ │ Header       │ │ │
│  │ ├────────────┤ │ ├──────────────┤ │ │
│  │ │ Messages   │ │ │ Tools        │ │ │
│  │ │ (flex: 1)  │ │ ├──────────────┤ │ │
│  │ ├────────────┤ │ │ Share        │ │ │
│  │ │ Input      │ │ ├──────────────┤ │ │
│  │ └────────────┘ │ │ History      │ │ │
│  │                │ │ (flex: 1)    │ │ │
│  │                │ └──────────────┘ │ │
│  └────────────────┴──────────────────┘ │
│                                        │
│ FloatingAssistant (positioned absolute)│
│ -bottom-32 -right-24 w-64 h-80        │
└─────────────────────────────────────────┘
```

### MessageBubble Layout
```
User Message:                Assistant Message:
┌────────────────┐          ┌────────────────┐
│ Can you help   │          │ Sure! 😊 Please│
│ visualize...?  │          │ provide more   │
│   7:54 PM      │          │ details...     │
└────────────────┘          │   7:55 PM      │
Right aligned,              └────────────────┘
Navy background             Left aligned,
                           White background
```

### ImagePreview Card Layout
```
Card 1 (-8° rotation)
    ┌──────────┐
    │          │ 48x48px (w-48 h-48)
    │ Card 1   │ 24px rounded
    │          │ z-10, left: 20%
    └──────────┘

        Card 2 (+6° rotation)
           ┌──────────┐
           │          │ 48x48px
           │ Card 2   │ 24px rounded
           │          │ z-20, left: 35%
           └──────────┘

              Card 3 (-4° rotation)
                 ┌──────────┐
                 │          │ 48x48px
                 │ Card 3   │ 24px rounded
                 │          │ z-15, left: 50%
                 └──────────┘

Overlap creates layered effect
```

## 🎯 Event Handlers

```
┌─────────────────────────────────────────┐
│ InputBar.tsx                            │
├─────────────────────────────────────────┤
│ onChange → setInput(value)              │
│ onKeyPress (Enter) → handleSend()       │
│ onClick (Send button) → handleSend()    │
│ onClick (Plus button) → placeholder    │
│                                        │
│ handleSend() calls:                    │
│ - Validate input                       │
│ - Call onSendMessage(input)            │
│ - Clear input state                    │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│ SidebarHeader.tsx                       │
├─────────────────────────────────────────┤
│ onClick (button) → setIsOpen(!isOpen)   │
│ onClick (option) → handleSelect()       │
│ onClick (copy icon) → handleCopy()      │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│ ToolsSection.tsx                        │
├─────────────────────────────────────────┤
│ onClick (tool button) → handleToolClick()│
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│ ChatHistory.tsx                         │
├─────────────────────────────────────────┤
│ onClick (history item) → handleItemClick()│
└─────────────────────────────────────────┘
```

## 🔄 Lifecycle & Rendering

### Initial Page Load
```
1. page.tsx mounts
   │
   ├─→ ChatContainer renders
   │   ├─→ ChatArea mounts
   │   │   ├─→ useState(initialMessages)
   │   │   ├─→ Render header
   │   │   ├─→ AnimatePresence wraps messages
   │   │   │   └─→ Each MessageBubble with stagger
   │   │   └─→ InputBar mounted
   │   │
   │   ├─→ Sidebar renders
   │   │   ├─→ SidebarHeader
   │   │   ├─→ ToolsSection
   │   │   ├─→ ShareButton
   │   │   └─→ ChatHistory
   │   │
   │   └─→ FloatingAssistant renders
   │       └─→ Animation starts (infinite loop)
   │
   └─→ All animations execute
       ├─→ Messages fade in with stagger
       ├─→ Components slide into view
       └─→ Assistant begins floating
```

### User Sends Message
```
Input state change
    │
    ├─→ ChatArea onSendMessage callback
    │   │
    │   ├─→ Validate input
    │   │
    │   ├─→ Create message object
    │   │
    │   ├─→ setMessages([...prev, newMessage])
    │   │   │
    │   │   └─→ ChatArea re-renders
    │   │
    │   ├─→ Clear input field
    │   │
    │   └─→ setTimeout(() => {
    │       └─→ Create assistant response
    │           └─→ setMessages([...prev, response])
    │   }, 500)
```

## 🎨 Color & Style Hierarchy

```
Background
├─ body: soft-grey (#f5f5f7)
│  gradient: blue-grey 135deg
│
├─ container: white/60 opacity
│  backdrop-blur: 12px
│
├─ text: navy (#1a1f3a)
│
├─ Messages:
│  ├─ User: navy (dark)
│  └─ Assistant: white with shadow
│
├─ Buttons:
│  ├─ Send: navy (primary)
│  ├─ Share: navy (primary)
│  └─ Tools: Gradient colors
│
└─ Accents:
   ├─ Cyan (#06B6D4)
   ├─ Pink (#EC4899)
   └─ Purple (#A855F7)
```

## 🚀 Performance Characteristics

### Rendering
```
Page Load:
- ChatContainer: 1 render
- ChatArea: 1-N renders (1 per message update)
- Sidebar: 1 render (unless interactive)
- FloatingAssistant: 1 render (animation only)

Message Update:
- ChatArea: 1 new render (state update)
- MessageBubble: 1 new render (new key)
- Other components: No re-render (no prop change)

Interactive Change (dropdown):
- SidebarHeader: 1 new render (state toggle)
- Other components: No re-render
```

### Animation Performance
```
GPU-Accelerated (60 FPS):
- Transform: translate, scale, rotate
- Opacity: opacity changes
- Framer Motion: Uses transform3d automatically

CSS Animations:
- Float animation: Uses transform
- Waveform: Uses height (non-GPU but acceptable)
```

---

This diagram provides a complete visual understanding of component structure, data flow, and interactions!
