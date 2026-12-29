FROM node:22-alpine

WORKDIR /app

COPY package*.json ./

RUN npm ci --fetch-retries=5 --fetch-timeout=120000

COPY . .

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]