# Modern AI Chatbot Application

A pixel-perfect, modern AI chatbot web application built with Next.js 14, Tailwind CSS, and Framer Motion.

## Features

✨ **Modern Design**
- Glassmorphism effect with backdrop blur
- Soft gradient background
- Smooth animations and transitions
- Responsive layout

💬 **Chat Interface**
- User and assistant message bubbles
- Voice message support with animated waveform
- Message timestamps
- Typing indicators

🎨 **UI Components**
- 3D overlapping card gallery with hover effects
- Floating AI assistant robot with animation
- Interactive sidebar with chat history
- Tools and integrations panel
- Share functionality

🚀 **Performance**
- Built with Next.js 14 App Router
- Framer Motion for smooth animations
- Tailwind CSS for optimized styling
- Fully static demo (no backend required)

## Project Structure

```
ai-chatbot-app/
├── app/
│   ├── layout.tsx          # Root layout
│   ├── page.tsx            # Main page
│   └── globals.css         # Global styles
├── components/
│   ├── ChatContainer.tsx   # Main container
│   ├── ChatArea.tsx        # Chat area with messages
│   ├── ChatHeader.tsx      # Chat header
│   ├── MessageBubble.tsx   # Message component
│   ├── ImagePreview.tsx    # 3D card gallery
│   ├── InputBar.tsx        # Input field
│   ├── Sidebar.tsx         # Right sidebar
│   ├── SidebarHeader.tsx   # Sidebar header with dropdown
│   ├── ToolsSection.tsx    # Tools/integrations
│   ├── ShareButton.tsx     # Share button
│   ├── ChatHistory.tsx     # Chat history list
│   └── FloatingAssistant.tsx # Floating robot
├── package.json            # Dependencies
├── tsconfig.json           # TypeScript config
├── next.config.js          # Next.js config
├── tailwind.config.js      # Tailwind config
└── postcss.config.js       # PostCSS config
```

## Getting Started

### Prerequisites
- Node.js 18+ 
- npm or yarn

### Installation

1. Navigate to the project directory:
```bash
cd ai-chatbot-app
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

4. Open [http://localhost:3000](http://localhost:3000) in your browser

## Build for Production

```bash
npm run build
npm start
```

## Technology Stack

- **Framework**: Next.js 14 with App Router
- **Styling**: Tailwind CSS 3
- **Animations**: Framer Motion 10
- **Icons**: Lucide React
- **Font**: Inter (Google Fonts)
- **Language**: TypeScript

## Design Specifications

### Colors
- Primary: Navy (#1a1f3a)
- Background: Soft gradient (blue-grey)
- Glass: White with 60% opacity
- Accents: Cyan, Pink, Purple

### Typography
- Font: Inter, 300-700 weights
- Clean, modern spacing
- Light typography weights

### Components
- Border radius: 32px (container), 20px (bubbles)
- Backdrop blur: 12px
- Shadows: Subtle, layered
- Animations: Smooth transitions, fade-in effects

### Layout
- Main container: 70% chat, 30% sidebar
- Full screen responsive
- Floating assistant outside main container

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Mobile)

## Performance Metrics

- Optimized bundle size
- Zero JavaScript external dependencies
- CSS-in-JS minimization via Tailwind
- Frame-based animations for 60 FPS

## Customization

### Colors
Edit `tailwind.config.js` colors section:
```js
colors: {
  navy: '#1a1f3a',
  'light-navy': '#2a2f4a',
  'soft-grey': '#f5f5f7',
}
```

### Animations
Modify keyframes in `tailwind.config.js`:
```js
keyframes: {
  float: { /* ... */ },
  slideUp: { /* ... */ },
}
```

### Layout
Adjust container width in `ChatContainer.tsx`:
```tsx
<div className="relative w-full max-w-7xl h-[90vh]">
```

## License

MIT License - Feel free to use this project for personal and commercial use.

## Support

For issues or questions, feel free to open an issue or contact the development team.

---

Made with ❤️ using Next.js, Tailwind CSS, and Framer Motion
