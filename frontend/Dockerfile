# Dockerfile for React + Vite Frontend
FROM node:24-alpine

# Set working directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy application files
COPY . .

# Expose Vite dev server port
EXPOSE 5173

# Set environment variable for API URL
# ENV VITE_API_URL=http://localhost:8080

# Run development server
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
