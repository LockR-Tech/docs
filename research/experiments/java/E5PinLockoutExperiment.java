package com.huynqb.laundrylocker.iot.experiment;

import com.huynqb.laundrylocker.common.dto.ApiResponse;
import com.huynqb.laundrylocker.iot.client.LockerClient;
import com.huynqb.laundrylocker.iot.client.OrderClient;
import com.huynqb.laundrylocker.iot.dto.OrderLookupResponse;
import com.huynqb.laundrylocker.iot.dto.VerifyPinResponse;
import com.huynqb.laundrylocker.iot.model.AccessAttempt;
import com.huynqb.laundrylocker.iot.repository.AccessAttemptRepository;
import com.huynqb.laundrylocker.iot.service.IotService;
import com.huynqb.laundrylocker.iot.service.LockerMqttService;
import com.huynqb.laundrylocker.iot.settings.IotRules;
import com.huynqb.laundrylocker.iot.settings.TestIotRules;
import org.junit.jupiter.api.Test;
import org.mockito.Mockito;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.boot.SpringBootConfiguration;
import org.springframework.boot.WebApplicationType;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;
import org.springframework.boot.autoconfigure.domain.EntityScan;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.ComponentScan;
import org.springframework.context.annotation.FilterType;
import org.springframework.data.jpa.repository.config.EnableJpaRepositories;

import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.mockito.ArgumentMatchers.anyString;

/** E5b (challenge C5): IotService.verifyAccess with a database; limit 5 wrong codes, lock 15 minutes (BR-09). */
class E5PinLockoutExperiment {

    static final int RUNS = Integer.getInteger("e5.runs", 100);
    static final String RIGHT = "246813";

    @SpringBootConfiguration
    @EnableAutoConfiguration
    @EntityScan("com.huynqb.laundrylocker.iot.model")
    @EnableJpaRepositories("com.huynqb.laundrylocker.iot.repository")
    @ComponentScan(basePackages = "com.huynqb.laundrylocker.iot.service", useDefaultFilters = false,
            includeFilters = @ComponentScan.Filter(type = FilterType.REGEX, pattern = ".*\\.(IotService|CodeGuessGuard)"))
    static class Config {
        @Bean
        OrderClient orderClient() {
            OrderClient mock = Mockito.mock(OrderClient.class);
            // Every box holds one stored parcel whose code is RIGHT + "-" + boxId in this laboratory.
            Mockito.when(mock.getByAccess(anyString())).thenAnswer(call -> {
                String code = call.getArgument(0);
                if (!code.startsWith(RIGHT + "-")) {          // what the Feign client throws for a 404 of order-service
                    throw new feign.FeignException.NotFound("ORDER_NOT_FOUND", feign.Request.create(
                            feign.Request.HttpMethod.GET, "/internal/orders/by-access", Map.of(), null,
                            java.nio.charset.StandardCharsets.UTF_8, null), null, Map.of());
                }
                long box = Long.parseLong(code.substring(RIGHT.length() + 1));
                return ApiResponse.ok(new OrderLookupResponse(box, 44L, 7L, null, box, "STORING", RIGHT, null, "SEND"));
            });
            return mock;
        }

        @Bean
        RabbitTemplate rabbitTemplate() {
            return Mockito.mock(RabbitTemplate.class);
        }

        @Bean
        LockerClient lockerClient() {
            return Mockito.mock(LockerClient.class);
        }

        @Bean
        LockerMqttService lockerMqttService() {
            return Mockito.mock(LockerMqttService.class);
        }

        @Bean
        IotRules iotRules() {
            return TestIotRules.of(Map.of("app.iot.lockout.max-attempts", 5, "app.iot.lockout.minutes", 15));
        }
    }

    record Try(boolean valid, String reason, double ms) {
    }

    static Try attempt(IotService s, long box, String code) {
        long t = System.nanoTime();
        try {
            VerifyPinResponse r = s.verifyAccess(box, code);
            return new Try(Boolean.TRUE.equals(r.valid()), r.reasonCode() == null ? "" : r.reasonCode(),
                    (System.nanoTime() - t) / 1e6);
        } catch (Throwable e) {
            return new Try(false, e.getClass().getSimpleName(), (System.nanoTime() - t) / 1e6);
        }
    }

    final List<String> rows = new ArrayList<>();

    void rows(String scenario, int run, List<Try> tries, int allowed) {
        int i = 0;
        for (Try t : tries) {
            rows.add(String.join(",", scenario, "" + run, "" + (++i), t.valid() ? "1" : "0",
                    "E_IOT_PIN_LOCKED".equals(t.reason()) ? "1" : "0", t.reason(), "" + allowed,
                    String.format(Locale.ROOT, "%.3f", t.ms())));
        }
    }

    @Test
    void run() throws Exception {
        Path db = Files.createTempDirectory("e5-");
        String url = System.getProperty("e5.db.url", "jdbc:h2:file:" + db.resolve("iot").toString().replace('\\', '/')
                + ";MODE=PostgreSQL;LOCK_TIMEOUT=10000");
        ConfigurableApplicationContext ctx = new SpringApplicationBuilder(Config.class)
                .web(WebApplicationType.NONE)
                .run("--spring.datasource.url=" + url,
                        "--spring.datasource.username=" + System.getProperty("e5.db.user", "sa"),
                        "--spring.datasource.password=" + System.getProperty("e5.db.password", ""),
                        "--spring.datasource.hikari.maximum-pool-size=30",
                        "--spring.jpa.hibernate.ddl-auto=update",
                        "--spring.jpa.properties.hibernate.hbm2ddl.create_namespaces=true",
                        "--spring.flyway.enabled=false", "--eureka.client.enabled=false",
                        "--spring.cloud.discovery.enabled=false",
                        "--logging.level.root=OFF", "--spring.main.banner-mode=off");
        IotService s = ctx.getBean(IotService.class);
        AccessAttemptRepository attempts = ctx.getBean(AccessAttemptRepository.class);
        for (int i = 0; i < 50; i++) {                       // warm-up, not recorded
            attempt(s, 900_000 + i, "000000");
        }
        for (int run = 1; run <= RUNS; run++) {
            long box = 10_000L + run * 10L;
            rows("P1 correct PIN", run, List.of(attempt(s, box, RIGHT + "-" + box)), 1);

            long b2 = box + 1;
            List<Try> five = new ArrayList<>();
            for (int k = 0; k < 5; k++) {
                five.add(attempt(s, b2, "00000" + k));
            }
            rows("P2 five wrong PINs", run, five, 0);
            rows("P3 correct PIN during the lockout", run, List.of(attempt(s, b2, RIGHT + "-" + b2)), 0);

            long b4 = box + 2;
            List<Try> four = new ArrayList<>();
            for (int k = 0; k < 4; k++) {
                four.add(attempt(s, b4, "00000" + k));
            }
            four.add(attempt(s, b4, RIGHT + "-" + b4));
            rows("P4 four wrong PINs then the correct one", run, four, 1);

            long b5 = box + 3;
            for (int k = 0; k < 5; k++) {
                attempt(s, b5, "00000" + k);
            }
            AccessAttempt a = attempts.findById(b5).orElseThrow();
            a.setLockedUntil(LocalDateTime.now().minusSeconds(1));
            attempts.save(a);
            rows("P5 correct PIN after the lock expired", run, List.of(attempt(s, b5, RIGHT + "-" + b5)), 1);

            long b6 = box + 4;
            ExecutorService pool = Executors.newFixedThreadPool(20);
            CountDownLatch go = new CountDownLatch(1);
            List<Future<Try>> futures = new ArrayList<>();
            for (int k = 0; k < 20; k++) {
                String code = String.format("%06d", k);
                futures.add(pool.submit(() -> {
                    go.await();
                    return attempt(s, b6, code);
                }));
            }
            go.countDown();
            List<Try> burst = new ArrayList<>();
            for (Future<Try> f : futures) {
                burst.add(f.get());
            }
            pool.shutdown();
            rows("P6 twenty wrong PINs at the same instant", run, burst, 0);
        }
        ctx.close();
        Path out = Path.of(System.getProperty("experiment.results", "target"));
        try (PrintWriter w = new PrintWriter(out.resolve(System.getProperty("e5.out", "e5b_attempts.csv")).toFile(), "UTF-8")) {
            w.println("scenario,run,attempt,accepted,locked,reason,allowed_openings,verify_ms");
            rows.forEach(w::println);
        }
    }
}
