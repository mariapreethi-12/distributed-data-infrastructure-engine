FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /src
COPY pom.xml .
COPY src ./src
RUN mvn -q -DskipTests package

FROM eclipse-temurin:17-jre
WORKDIR /app
COPY --from=build /src/target/java-ingestor-1.0.0.jar /app/ingestor.jar
ENTRYPOINT ["java", "-jar", "/app/ingestor.jar"]

