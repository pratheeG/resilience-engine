# ── Stage 1: Build ────────────────────────────────────────────────────────────
FROM maven:3.9-eclipse-temurin-17 AS builder
WORKDIR /app
COPY pom.xml .
RUN mvn dependency:go-offline -B
COPY src ./src
RUN mvn clean package -DskipTests -B

# ── Stage 2: Runtime (Non-root UID 1000 for GKE Autopilot) ────────────────────
FROM eclipse-temurin:17-jre-alpine
WORKDIR /app

RUN addgroup -g 1000 -S chaos && adduser -u 1000 -S chaos -G chaos
COPY --from=builder /app/target/chaos-app-1.0.0.jar app.jar
RUN chown 1000:1000 app.jar

USER 1000:1000
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
