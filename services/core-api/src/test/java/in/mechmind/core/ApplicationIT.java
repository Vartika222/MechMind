package in.mechmind.core;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.jdbc.core.JdbcTemplate;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.utility.DockerImageName;

/** Boots the full app against pgvector Postgres and checks the Flyway baseline ran. */
@SpringBootTest
@Testcontainers(disabledWithoutDocker = true)
class ApplicationIT {
  @Container @ServiceConnection
  static PostgreSQLContainer<?> postgres =
      new PostgreSQLContainer<>(
          DockerImageName.parse("pgvector/pgvector:pg16").asCompatibleSubstituteFor("postgres"));

  @Autowired JdbcTemplate jdbc;

  @Test
  void flywayBaselineApplied() {
    String v =
        jdbc.queryForObject(
            "SELECT value FROM app.schema_info WHERE key = 'baseline'", String.class);
    assertThat(v).isEqualTo("v1");
  }
}
