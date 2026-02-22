#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}  NCERT Doubt Solver - Starting All Services  ${NC}"
echo -e "${GREEN}=========================================${NC}"

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Function to check if port is in use
check_port() {
    lsof -i:$1 > /dev/null 2>&1
}

# Kill existing processes on ports
kill_port() {
    if check_port $1; then
        echo -e "${YELLOW}Port $1 is in use, cleaning up...${NC}"
        lsof -ti:$1 | xargs kill -9 2>/dev/null
        sleep 1
    fi
}

# Start Backend
start_backend() {
    echo -e "\n${CYAN}>>> Preparing Backend (FastAPI on port 8000)...${NC}"
    cd "$SCRIPT_DIR/backend"
    
    # Detect venv
    VENV_PATH=""
    if [ -d "venv" ]; then VENV_PATH="venv";
    elif [ -d "myenv" ]; then VENV_PATH="myenv";
    fi
    
    if [ -n "$VENV_PATH" ]; then
        source "$VENV_PATH/bin/activate"
        # Check if uvicorn is installed, if not install requirements
        if ! command -v uvicorn &> /dev/null; then
            echo -e "${YELLOW}Installing backend dependencies...${NC}"
            pip install -r requirements.txt
        fi
    else
        echo -e "${YELLOW}Warning: No virtual environment found. Using system Python...${NC}"
    fi

    echo -e "${GREEN}Starting backend process...${NC}"
    python scripts/api_server.py > /tmp/ncert_backend.log 2>&1 &
    BACKEND_PID=$!
    echo $BACKEND_PID > /tmp/ncert_backend.pid
}

# Start Chatbot App
start_chatbot() {
    echo -e "\n${CYAN}>>> Preparing Chatbot App (Next.js on port 3000)...${NC}"
    cd "$SCRIPT_DIR/ai-chatbot-app"
    
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}Installing chatbot dependencies...${NC}"
        npm install
    fi
    
    echo -e "${GREEN}Starting chatbot process...${NC}"
    npm run dev > /tmp/ncert_chatbot.log 2>&1 &
    CHATBOT_PID=$!
    echo $CHATBOT_PID > /tmp/ncert_chatbot.pid
}

# Start Landing Page
start_landing() {
    echo -e "\n${CYAN}>>> Preparing Landing Page (Vite on port 5173)...${NC}"
    cd "$SCRIPT_DIR/Frontend"
    
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}Installing landing page dependencies...${NC}"
        npm install
    fi
    
    echo -e "${GREEN}Starting landing page process...${NC}"
    npm run dev > /tmp/ncert_landing.log 2>&1 &
    LANDING_PID=$!
    echo $LANDING_PID > /tmp/ncert_landing.pid
}

# Stop all services
stop_services() {
    echo -e "\n${YELLOW}Stopping all services...${NC}"
    
    # Kill by stored PIDs
    [ -f /tmp/ncert_backend.pid ] && kill $(cat /tmp/ncert_backend.pid) 2>/dev/null && rm /tmp/ncert_backend.pid
    [ -f /tmp/ncert_chatbot.pid ] && kill $(cat /tmp/ncert_chatbot.pid) 2>/dev/null && rm /tmp/ncert_chatbot.pid
    [ -f /tmp/ncert_landing.pid ] && kill $(cat /tmp/ncert_landing.pid) 2>/dev/null && rm /tmp/ncert_landing.pid
    
    # Residual cleanup by port
    kill_port 8000
    kill_port 3000
    kill_port 5173
    
    echo -e "${GREEN}All services stopped!${NC}"
}

# Monitor services and opening browser as soon as landing page is ready
monitor_startup() {
    echo -e "\n${YELLOW}Waiting for services to initialize...${NC}"
    
    BACKEND_READY=false
    CHATBOT_READY=false
    LANDING_READY=false
    BROWSER_OPENED=false
    
    # Maximum wait time: 60 seconds
    for i in {1..60}; do
        if [ "$LANDING_READY" = false ] && curl -s http://localhost:5173 > /dev/null 2>&1; then
            echo -e "${GREEN}✓ Landing Page (5173) is READY!${NC}"
            LANDING_READY=true
            
            # Open browser as soon as landing page is ready
            if [ "$BROWSER_OPENED" = false ]; then
                echo -e "${YELLOW}Opening Landing Page in your browser...${NC}"
                open http://localhost:5173 2>/dev/null || echo -e "Please open http://localhost:5173 in your browser."
                BROWSER_OPENED=true
            fi
        fi

        if [ "$BACKEND_READY" = false ] && curl -s http://localhost:8000/health > /dev/null 2>&1; then
            echo -e "${GREEN}✓ Backend (8000) is READY!${NC}"
            BACKEND_READY=true
        fi
        
        if [ "$CHATBOT_READY" = false ] && curl -s http://localhost:3000 > /dev/null 2>&1; then
            echo -e "${GREEN}✓ Chatbot App (3000) is READY!${NC}"
            CHATBOT_READY=true
        fi
        
        if [ "$BACKEND_READY" = true ] && [ "$CHATBOT_READY" = true ] && [ "$LANDING_READY" = true ]; then
            echo -e "\n${GREEN}🚀 ALL SERVICES ARE LIVE!${NC}"
            echo -e "${CYAN}Landing Page: http://localhost:5173${NC}"
            echo -e "${CYAN}Chatbot App:  http://localhost:3000${NC}"
            echo -e "${CYAN}Backend API:  http://localhost:8000/docs${NC}"
            return 0
        fi
        
        echo -n "."
        sleep 1
    done
    
    if [ "$BROWSER_OPENED" = false ]; then
        echo -e "\n${RED}Timed out waiting for Landing Page.${NC}"
    fi
    return 1
}

# Status function
show_status() {
    echo -e "\n${GREEN}Service Status:${NC}"
    check_port 8000 && echo -e "  ${GREEN}✓ Backend (8000)${NC}" || echo -e "  ${RED}✗ Backend (8000)${NC}"
    check_port 3000 && echo -e "  ${GREEN}✓ Chatbot Chat (3000)${NC}" || echo -e "  ${RED}✗ Chatbot Chat (3000)${NC}"
    check_port 5173 && echo -e "  ${GREEN}✓ Landing Page (5173)${NC}" || echo -e "  ${RED}✗ Landing Page (5173)${NC}"
}

# Main Execution Flow
case "${1:-start}" in
    start)
        echo -e "${YELLOW}Initializing environment...${NC}"
        kill_port 8000
        kill_port 3000
        kill_port 5173
        
        # Start everything in background functions to allow parallel setup
        start_backend &
        start_chatbot &
        start_landing &
        
        # Monitor progress
        monitor_startup
        
        echo -e "\n${YELLOW}Logs are available at /tmp/ncert_*.log${NC}"
        echo -e "${GREEN}Keep this terminal open to keep services running.${NC}"
        echo -e "${RED}Press Ctrl+C to stop everything.${NC}"
        
        trap "stop_services; exit" INT TERM
        wait
        ;;
    ai-only)
        echo -e "${YELLOW}Starting AI Engine & Chatbot ONLY (Hybrid Mode)...${NC}"
        kill_port 8000
        kill_port 3000
        
        start_backend &
        start_chatbot &
        
        echo -e "\n${YELLOW}Waiting for services...${NC}"
        # Simplified monitor for AI-only mode
        for i in {1..60}; do
            if curl -s http://localhost:8000/health > /dev/null 2>&1 && curl -s http://localhost:3000 > /dev/null 2>&1; then
                echo -e "\n${GREEN}🚀 AI ENGINE & CHATBOT ARE READY!${NC}"
                echo -e "${CYAN}Chatbot App:  http://localhost:3000${NC}"
                echo -e "${CYAN}Backend API:  http://localhost:8000/docs${NC}"
                echo -e "\n${YELLOW}You can now use your Vercel-hosted Landing Page.${NC}"
                break
            fi
            echo -n "."
            sleep 1
        done
        
        trap "stop_services; exit" INT TERM
        wait
        ;;
    stop)
        stop_services
        ;;
    restart)
        stop_services
        $0 start
        ;;
    status)
        show_status
        ;;
    *)
        echo "Usage: $0 {start|ai-only|stop|restart|status}"
        echo "  start:   Runs everything locally (Default)"
        echo "  ai-only: Runs Backend & Chatbot only (Use if Landing Page is on Vercel)"
        exit 1
        ;;
esac

