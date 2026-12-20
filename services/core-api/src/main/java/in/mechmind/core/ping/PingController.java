package in.mechmind.core.ping;

import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** Smoke endpoint until real modules land. Liveness is also at /actuator/health. */
@RestController
public class PingController {
  @GetMapping("/v1/ping")
  public Map<String, String> ping() {
    return Map.of("status", "ok", "service", "core-api");
  }
}
