# Architecture Documentation

## Overview

The AI Chatbot application follows a modern, component-based architecture using Next.js 14 with the App Router. The design emphasizes separation of concerns, reusability, and performance.

## Directory Structure

```
ai-chatbot-app/
├── app/                          # Next.js App Router
│   ├── layout.tsx               # Root layout wrapper
│   ├── page.tsx                 # Home page
│   └── globals.css              # Global styles & animations
├── components/                   # Reusable React components
│   ├── ChatContainer.tsx        # Main layout container
│   ├── ChatArea.tsx             # Message display & management
│   ├── ChatHeader.tsx           # Header with title
│   ├── MessageBubble.tsx        # Individual message component
│   ├── ImagePreview.tsx         # 3D card gallery
│   ├── InputBar.tsx             # Message input field
│   ├── Sidebar.tsx              # Right sidebar wrapper
│   ├── SidebarHeader.tsx        # Sidebar header & dropdown
│   ├── ToolsSection.tsx         # Integration tools list
│   ├── ShareButton.tsx          # Share functionality button
│   ├── ChatHistory.tsx          # Conversation history
│   └── FloatingAssistant.tsx    # Floating robot assistant
├── public/                       # Static assets
├── package.json                 # Dependencies
├── tsconfig.json                # TypeScript configuration
├── next.config.js               # Next.js configuration
├── tailwind.config.js           # Tailwind CSS configuration
├── postcss.config.js            # PostCSS configuration
└── README.md                    # Project documentation
```

## Component Hierarchy

```
Home (page.tsx)
└── ChatContainer
    ├── ChatArea
    │   ├── ChatHeader
    │   ├── Messages Area
    │   │   ├── MessageBubble (User)
    │   │   ├── MessageBubble (Assistant)
    │   │   └── ImagePreview
    │   └── InputBar
    ├── Sidebar
    │   ├── SidebarHeader
    │   ├── ToolsSection
    │   ├── ShareButton
    │   └── ChatHistory
    └── FloatingAssistant
```

## Component Details

### ChatContainer
**Responsibility**: Main layout wrapper
- Manages overall layout structure
- Coordinates left chat area (70%) and right sidebar (30%)
- Positions floating assistant
- Provides container styling with glassmorphism

### ChatArea
**Responsibility**: Message display and management
- State management for messages
- Handles message creation and display
- Manages animations for incoming messages
- Coordinates sub-components (header, messages, input)

**Props**: None (self-contained)

**State**:
```typescript
messages: Array<{
  id: string
  type: 'user' | 'assistant'
  content: string
  timestamp: string
  hasAudio?: boolean
  hasImage?: boolean
}>
```

### MessageBubble
**Responsibility**: Individual message rendering
- Renders different styles for user/assistant
- Supports text, audio, and image messages
- Displays timestamps
- Applies appropriate styling and alignment

**Props**:
```typescript
interface MessageBubbleProps {
  message: {
    type: 'user' | 'assistant'
    content: string
    timestamp: string
    hasAudio?: boolean
  }
}
```

### ImagePreview
**Responsibility**: 3D overlapping card gallery
- Renders multiple overlapping cards
- Applies 3D rotation and scaling
- Handles hover animations
- Provides visual feedback

**Features**:
- 3 overlapping cards with different rotations
- Smooth fade-in animation on appear
- Scale effect on hover (1.05x)
- Soft shadows and rounded corners

### InputBar
**Responsibility**: Message input interface
- Text input field with placeholder
- Send button with disabled state
- Plus icon for additional options
- Enter key submission support

**Props**:
```typescript
interface InputBarProps {
  onSendMessage: (message: string) => void
}
```

### Sidebar
**Responsibility**: Right sidebar layout
- Contains header, tools, share button, and history
- Manages sidebar layout
- Coordinates sub-components

**Sub-components**:
- SidebarHeader: Version selector dropdown
- ToolsSection: Integration tools with badges
- ShareButton: Share conversation button
- ChatHistory: Grouped conversation history

### FloatingAssistant
**Responsibility**: Interactive floating robot
- Animated 3D robot figure
- Floating animation (translateY)
- Message bubble with pulsing animation
- Positioned outside main container

## State Management

Currently uses React's built-in state (useState) for simplicity.

**Future Enhancement**: For complex state management, consider:
- Context API for global state
- Redux/Zustand for advanced state
- TanStack Query for server state

## Styling Architecture

### Tailwind CSS Approach
- Utility-first CSS classes
- Custom configuration in `tailwind.config.js`
- Global styles in `app/globals.css`
- Component-scoped utility classes

### Color System
```js
colors: {
  navy: '#1a1f3a',        // Primary dark
  'light-navy': '#2a2f4a', // Secondary dark
  'soft-grey': '#f5f5f7',  // Background
  'glass-white': 'rgba(255, 255, 255, 0.6)' // Glass effect
}
```

### Custom Utilities
- `.glass-effect`: Glassmorphism styling
- `.glass-shadow`: Soft shadow effect
- `.transition-smooth`: Smooth transitions
- `.animate-float`: Floating animation

## Animation System

### Framer Motion Integration
- Used for component animations
- Message fade-in and slide-up
- Hover state animations
- Floating assistant movement

### CSS Animations
- Waveform animation for audio
- Float animation for assistant
- Global transition classes

## Data Flow

### Message Flow
```
1. User types in InputBar
2. InputBar calls onSendMessage callback
3. ChatArea receives message
4. ChatArea updates state
5. ChatArea re-renders with new message
6. AnimatePresence triggers animation
7. Message appears with fade + slide
8. Simulated assistant response (500ms delay)
```

### UI Interactions
```
User Action → Component Handler → State Update → Re-render → Animation
```

## Performance Optimizations

### Rendering
- Memoization for heavy components (future)
- Dynamic imports for lazy loading (future)
- Virtual scrolling for long lists (future)

### Animation
- GPU-accelerated transforms
- Will-change for animated elements
- Reduced motion support (future)

### Bundle Size
- Tree-shaking unused code
- CSS purging with Tailwind
- Minification in production

## TypeScript Implementation

### Type Safety
- All components typed
- Props interfaces defined
- Message type unions
- Strict null checks

### Component Props Example
```typescript
interface ChatAreaProps {
  // Component-specific props
}

export default function ChatArea(props: ChatAreaProps) {
  // Implementation
}
```

## Browser Compatibility

### Supported Browsers
- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers with ES6+ support

### Modern Web APIs Used
- CSS Grid and Flexbox
- CSS Grid Gap
- Backdrop Filter
- CSS Custom Properties (for future use)
- CSS Transforms and Animations

## Accessibility Considerations

### Current Implementation
- Semantic HTML structure
- Button role for interactive elements
- Alt text support for images

### Future Enhancements
- ARIA labels for components
- Keyboard navigation
- Focus management
- Screen reader support
- High contrast mode

## Security Measures

### Current Implementation
- XSS protection via React
- CSP-ready structure

### Future Enhancements
- Input sanitization
- Rate limiting for messages
- Authentication system
- HTTPS enforcement
- Secure data transmission

## Error Handling

### Current Approach
- Try-catch in async operations
- Fallback UI states

### Future Implementation
- Error boundary components
- User-friendly error messages
- Error logging service
- Recovery mechanisms

## Testing Strategy

### Unit Tests
- Component rendering
- Props validation
- State changes

### Integration Tests
- Message flow
- Component interactions
- Animation timing

### E2E Tests
- Full user workflows
- Cross-browser compatibility

## Deployment Architecture

### Development
- Local development server
- Hot module replacement
- Source maps for debugging

### Production
- Static export (optional)
- Server-side rendering
- Edge caching
- CDN distribution

## Scalability Considerations

### For Additional Features
1. **Database Integration**: Add Prisma for persistence
2. **Authentication**: Integrate Auth0/NextAuth
3. **API Routes**: Create `app/api` routes
4. **WebSocket**: Real-time message updates
5. **File Upload**: Implement file handling

### Code Organization
- Keep components focused and single-purpose
- Extract business logic to utilities
- Create custom hooks for reusable logic
- Maintain clear component boundaries

## Documentation

### Code Comments
- JSDoc for functions
- Inline comments for complex logic
- Component purpose at top

### README Files
- Main README.md for overview
- INSTALLATION.md for setup
- ARCHITECTURE.md (this file) for technical details

## Future Roadmap

### Phase 1
- [ ] Backend API integration
- [ ] Database setup with Prisma
- [ ] User authentication

### Phase 2
- [ ] Real-time messaging with WebSockets
- [ ] File upload and sharing
- [ ] Voice/audio support

### Phase 3
- [ ] Advanced search
- [ ] Conversation export
- [ ] Custom themes
- [ ] Mobile app

## Contributing

### Code Style
- Follow ESLint rules
- Use Prettier for formatting
- Maintain TypeScript strict mode
- Comment complex logic

### Pull Request Process
1. Fork repository
2. Create feature branch
3. Implement feature with tests
4. Update documentation
5. Submit pull request

---

For more information, see README.md or INSTALLATION.md
