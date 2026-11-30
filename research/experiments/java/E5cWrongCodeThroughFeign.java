package com.huynqb.laundrylocker.iot.experiment;

import com.huynqb.laundrylocker.iot.client.LockerClient;
import com.huynqb.laundrylocker.iot.client.OrderClient;
import com.huynqb.laundrylocker.iot.dto.VerifyPinResponse;
import com.huynqb.laundrylocker.iot.model.AccessAttempt;
import com.huynqb.laundrylocker.iot.repository.AccessAttemptRepository;
import com.huynqb.laundrylocker.iot.service.IotService;
import com.huynqb.laundrylocker.iot.service.LockerMqttService;
import com.huynqb.laundrylocker.iot.settings.IotRules;
import com.huynqb.laundrylocker.iot.settings.TestIotRules;
import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.Test;
import org.mockito.Mockito;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.boot.SpringBootConfiguration;
import org.springframework.boot.WebApplicationType;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;
import org.springframework.boot.autoconfigure.domain.EntityScan;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.cloud.openfeign.EnableFeignClients;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.ComponentScan;
import org.springframework.context.annotation.FilterType;
import org.springframework.data.jpa.repository.config.EnableJpaRepositories;

import java.io.PrintWriter;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.Executors;

/**
 * E5c (challenge C5): the same verifyAccess as E5b, but the order look-up goes through the product's real Feign client
 * and circuit breaker (settings of iot-service/application.yml). A small HTTP server answers like order-service:
 * 400 ORDER_NOT_FOUND for a wrong code. E5b replaces that client by a stub and therefore cannot see this path.
 */
class E5cWrongCodeThroughFeign {

    static final int RUNS = Integer.getInteger("e5.runs", 100);
    static final String RIGHT = "246813";

    @SpringBootConfiguration
    @EnableAutoConfiguration
    @EntityScan("com.huynqb.laundrylocker.iot.model")
    @EnableJpaRepositories("com.huynqb.laundrylocker.iot.repository")
    @EnableFeignClients(clients = OrderClient.class)
    @ComponentScan(basePackages = "com.huynqb.laundrylocker.iot.service", useDefaultFilters = false,
            includeFilters = @ComponentScan.Filter(type = FilterType.REGEX, pattern = ".*\\.(IotService|CodeGuessGuard)"))
    static class Config {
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

    final List<String> rows = new ArrayList<>();

    void series(String variant, boolean breaker, int port) throws Exception {
        Path db = Files.createTempDirectory("e5c-");
        ConfigurableApplicationContext ctx = new SpringApplicationBuilder(Config.class)
                .web(WebApplicationType.NONE)
                .run("--spring.datasource.url=" + System.getProperty("e5.db.url", "jdbc:h2:file:"
                                + db.resolve("iot").toString().replace('\\', '/') + ";MODE=PostgreSQL"),
                        "--spring.datasource.username=" + System.getProperty("e5.db.user", "sa"),
                        "--spring.datasource.password=" + System.getProperty("e5.db.password", ""),
                        "--spring.jpa.hibernate.ddl-auto=update",
                        "--spring.jpa.properties.hibernate.hbm2ddl.create_namespaces=true",
                        "--spring.flyway.enabled=false", "--eureka.client.enabled=false",
                        "--spring.cloud.discovery.enabled=false",
                        "--spring.cloud.openfeign.circuitbreaker.enabled=" + breaker,
                        "--spring.cloud.openfeign.client.config.order-service.url=http://localhost:" + port,
                        "--logging.level.root=OFF", "--spring.main.banner-mode=off");
        IotService s = ctx.getBean(IotService.class);
        AccessAttemptRepository attempts = ctx.getBean(AccessAttemptRepository.class);
        try {
            ctx.getBean(OrderClient.class).getByAccess("000000");
        } catch (Throwable e) {
            StringBuilder chain = new StringBuilder();
            for (Throwable t = e; t != null; t = t.getCause()) {
                chain.append(chain.isEmpty() ? "" : " <- ").append(t.getClass().getSimpleName());
            }
            System.out.println("E5C " + variant + ": exception seen by IotService: " + chain);
        }
        for (int run = 1; run <= RUNS; run++) {
            long box = (breaker ? 10_000L : 20_000L) + run;
            StringBuilder reasons = new StringBuilder();
            int wrongValid = 0;
            for (int i = 0; i < 7; i++) {
                VerifyPinResponse r = s.verifyAccess(box, "00000" + i);
                wrongValid += Boolean.TRUE.equals(r.valid()) ? 1 : 0;
                reasons.append(reasons.isEmpty() ? "" : " ").append(r.reasonCode() == null ? "WRONG" : r.reasonCode());
            }
            AccessAttempt a = attempts.findById(box).orElse(null);
            boolean locked = a != null && a.getLockedUntil() != null;
            int counted = a == null ? 0 : a.getFailedCount();
            VerifyPinResponse right = s.verifyAccess(box, RIGHT + "-" + box);
            rows.add(String.join(",", variant, "" + run, "7", "" + wrongValid, "" + counted, locked ? "1" : "0",
                    Boolean.TRUE.equals(right.valid()) ? "1" : "0", reasons));
        }
        ctx.close();
    }

    @Test
    void run() throws Exception {
        HttpServer http = HttpServer.create(new InetSocketAddress("localhost", 0), 0);
        http.setExecutor(Executors.newFixedThreadPool(4));
        http.createContext("/internal/orders/by-access", x -> {
            String code = x.getRequestURI().getQuery().replaceFirst(".*code=", "");
            boolean ok = code.startsWith(RIGHT + "-");
            String box = ok ? code.substring(RIGHT.length() + 1) : "0";
            byte[] body = (ok
                    ? "{\"success\":true,\"data\":{\"id\":" + box + ",\"userId\":44,\"lockerId\":7,\"receiveBoxId\":" + box
                    + ",\"status\":\"STORING\",\"pinCode\":\"" + RIGHT + "\",\"type\":\"SEND\"}}"
                    : "{\"success\":false,\"code\":\"ORDER_NOT_FOUND\",\"message\":\"Order not found for PIN\"}")
                    .getBytes(StandardCharsets.UTF_8);
            x.getResponseHeaders().add("Content-Type", "application/json");
            x.sendResponseHeaders(ok ? 200 : 400, body.length);
            x.getResponseBody().write(body);
            x.close();
        });
        http.start();
        series("circuit breaker on (product)", true, http.getAddress().getPort());
        series("circuit breaker off (control)", false, http.getAddress().getPort());
        http.stop(0);
        Path out = Path.of(System.getProperty("experiment.results", "target"), System.getProperty("e5.out", "e5c_runs.csv"));
        try (PrintWriter w = new PrintWriter(Files.newBufferedWriter(out))) {
            w.println("variant,run,wrong_codes,wrong_accepted,counted,locked,right_code_accepted_after,reasons");
            rows.forEach(w::println);
        }
        System.out.println("E5C rows " + rows.size() + " -> " + out);
    }
}
