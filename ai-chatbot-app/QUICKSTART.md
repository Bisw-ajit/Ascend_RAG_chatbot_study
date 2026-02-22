# Quick Start Guide

Get the AI Chatbot running in 60 seconds!

## Prerequisites

- Node.js 18+ installed
- npm, yarn, or pnpm

## Quick Setup

### 1. Install Dependencies
```bash
cd ai-chatbot-app
npm install
```

### 2. Start Development Server
```bash
npm run dev
```

### 3. Open in Browser
```
http://localhost:3000
```

That's it! 🎉

## What You'll See

- Modern AI chatbot interface
- Glassmorphic design with animations
- Chat area with message history
- 3D card gallery
- Floating AI assistant robot
- Interactive sidebar with tools

## Key Features to Try

### Send Messages
1. Click the input field at bottom
2. Type your message
3. Press Enter or click send button
4. See animated response

### Interact with UI
- Hover over cards in gallery (they scale up)
- Click version dropdown in sidebar
- Explore chat history sections
- Watch floating assistant animation

### Responsive Design
Try resizing your browser window - the layout adapts!

## Next Steps

### Customize
Edit these files to customize:
- **Colors**: `tailwind.config.js`
- **Layout**: `components/ChatContainer.tsx`
- **Messages**: `components/ChatArea.tsx`
- **Styles**: `app/globals.css`

### Add Features
Create new components in `components/` folder:
```tsx
'use client'

import React from 'react'
import { motion } from 'framer-motion'

export default function MyComponent() {
  return (
    <motion.div
      animate={{ opacity: 1 }}
      initial={{ opacity: 0 }}
    >
      My Component
    </motion.div>
  )
}
```

### Deploy
Deploy to Vercel in one click:
```bash
vercel
```

Or follow the Deployment section in INSTALLATION.md

## Production Build

```bash
npm run build
npm start
```

Opens optimized production build at `http://localhost:3000`

## Troubleshooting

**Port 3000 in use?**
```bash
npm run dev -- -p 3001
```

**Dependencies issues?**
```bash
rm -rf node_modules package-lock.json
npm install
```

**Styles not applying?**
Check `tailwind.config.js` content array includes all component paths

## File Structure Overview

```
📁 components/          # React components
📁 app/                # Next.js pages
📄 tailwind.config.js  # Styling config
📄 package.json        # Dependencies
📄 README.md           # Full documentation
```

## Technology Stack

- **Next.js 14** - React framework
- **Tailwind CSS** - Styling
- **Framer Motion** - Animations
- **TypeScript** - Type safety
- **Lucide Icons** - Icons

## Learn More

- Read [README.md](./README.md) for full feature overview
- Check [INSTALLATION.md](./INSTALLATION.md) for detailed setup
- See [ARCHITECTURE.md](./ARCHITECTURE.md) for technical details

## Need Help?

1. Check the documentation files above
2. Review component comments
3. Check Tailwind/Next.js docs
4. Explore example components

---

Happy coding! 🚀 Build something amazing!
