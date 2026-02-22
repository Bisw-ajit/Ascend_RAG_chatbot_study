# Installation Guide

## System Requirements

- **Node.js**: 18.17+ LTS
- **npm**: 9.0+ or yarn 1.22+
- **Operating System**: macOS, Windows, or Linux
- **Browser**: Modern browser with ES6+ support

## Step-by-Step Setup

### 1. Clone or Download the Project

```bash
# If you have git
git clone <repository-url>
cd ai-chatbot-app

# Or extract the downloaded zip file
unzip ai-chatbot-app.zip
cd ai-chatbot-app
```

### 2. Install Dependencies

Using npm:
```bash
npm install
```

Or using yarn:
```bash
yarn install
```

Or using pnpm:
```bash
pnpm install
```

### 3. Setup Environment Variables (Optional)

Copy the example environment file:
```bash
cp .env.example .env.local
```

The application runs perfectly fine without custom environment variables for the demo.

### 4. Run Development Server

```bash
npm run dev
```

The application will start at `http://localhost:3000`

### 5. Build for Production

```bash
npm run build
npm start
```

## Troubleshooting

### Port 3000 Already in Use

If port 3000 is busy, you can specify a different port:
```bash
npm run dev -- -p 3001
```

### Module Not Found Errors

Clear node_modules and reinstall:
```bash
rm -rf node_modules package-lock.json
npm install
```

### Tailwind Classes Not Applying

Ensure all component files are listed in `tailwind.config.js` content array:
```js
content: [
  './app/**/*.{js,ts,jsx,tsx}',
  './components/**/*.{js,ts,jsx,tsx}',
]
```

### Build Errors

Try clearing Next.js cache:
```bash
rm -rf .next
npm run build
```

## Development Workflow

### Code Structure

```
components/
├── ChatContainer.tsx      # Main layout wrapper
├── ChatArea.tsx          # Message display area
├── InputBar.tsx          # Message input
├── Sidebar.tsx           # Right sidebar
└── ...other components
```

### Adding New Features

1. Create component in `/components` folder
2. Use TypeScript for type safety
3. Import Framer Motion for animations
4. Use Tailwind classes for styling
5. Export as default export

Example:
```tsx
'use client'

import React from 'react'
import { motion } from 'framer-motion'

export default function NewComponent() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="p-4 rounded-lg bg-white"
    >
      Content
    </motion.div>
  )
}
```

### Modifying Styles

1. Global styles: Edit `app/globals.css`
2. Tailwind config: Edit `tailwind.config.js`
3. Component styles: Use Tailwind classes in JSX

## Performance Optimization

### Bundle Analysis

```bash
npm install -D @next/bundle-analyzer
```

Update `next.config.js`:
```js
const withBundleAnalyzer = require('@next/bundle-analyzer')({
  enabled: process.env.ANALYZE === 'true',
})

module.exports = withBundleAnalyzer(nextConfig)
```

Run:
```bash
ANALYZE=true npm run build
```

### Image Optimization

Use Next.js Image component:
```tsx
import Image from 'next/image'

<Image
  src="/image.png"
  alt="Description"
  width={100}
  height={100}
/>
```

## Deployment

### Vercel (Recommended)

1. Push code to GitHub
2. Connect to Vercel at vercel.com
3. Select the project
4. Deploy with default settings

### Docker

Create `Dockerfile`:
```dockerfile
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

EXPOSE 3000
CMD ["npm", "start"]
```

Build and run:
```bash
docker build -t ai-chatbot .
docker run -p 3000:3000 ai-chatbot
```

### Traditional Server

1. Build the project:
```bash
npm run build
```

2. Copy `.next`, `public`, and `node_modules` to server
3. Run on server:
```bash
npm start
```

## Database Setup (Future)

When adding backend functionality:

1. Install database client:
```bash
npm install prisma @prisma/client
npm install -D prisma
```

2. Initialize Prisma:
```bash
npx prisma init
```

3. Create `.env.local`:
```
DATABASE_URL="postgresql://user:password@localhost:5432/chatbot"
```

4. Generate Prisma client:
```bash
npx prisma generate
```

## Testing

### Unit Tests

```bash
npm install -D jest @testing-library/react @testing-library/jest-dom
```

Create `jest.config.js`:
```js
const nextJest = require('next/jest')

module.exports = nextJest({
  dir: './',
})({
  testEnvironment: 'jest-environment-jsdom',
})
```

Run tests:
```bash
npm test
```

## Debugging

### Enable Debug Logging

```bash
DEBUG=* npm run dev
```

### Chrome DevTools

- Right-click → Inspect
- Open DevTools
- Use Console, Network, Performance tabs

### VSCode Debugging

Create `.vscode/launch.json`:
```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Next.js",
      "type": "node",
      "request": "launch",
      "program": "${workspaceFolder}/node_modules/.bin/next",
      "args": ["dev"],
      "cwd": "${workspaceFolder}"
    }
  ]
}
```

## Performance Monitoring

### Lighthouse Audit

1. Open DevTools (F12)
2. Go to Lighthouse tab
3. Select "Generate report"
4. Review metrics and recommendations

### Core Web Vitals

- LCP (Largest Contentful Paint): < 2.5s
- FID (First Input Delay): < 100ms
- CLS (Cumulative Layout Shift): < 0.1

## Next Steps

1. Read the README.md for feature overview
2. Explore component files
3. Modify colors and styles in `tailwind.config.js`
4. Add your own chat features
5. Deploy to production

## Support & Resources

- [Next.js Documentation](https://nextjs.org/docs)
- [Tailwind CSS Docs](https://tailwindcss.com/docs)
- [Framer Motion Docs](https://www.framer.com/motion/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)

---

Happy coding! 🚀
