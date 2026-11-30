package com.huynqb.laundrylocker.iot.experiment;

import com.huynqb.laundrylocker.iot.client.LockerClient;
import com.huynqb.laundrylocker.iot.client.OrderClient;
import com.huynqb.laundrylocker.iot.dto.UnlockWithCodeRequest;
import com.huynqb.laundrylocker.iot.dto.VerifyPinResponse;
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
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * E5d (challenge C5): guessing at the kiosk, which sends a code without a box number, through the real Feign client and
 * circuit breaker. `looked_up` counts the guesses that really reached the order service: that is what an attacker gains.
 * The same class runs on the code before and after the fix (the caller address is passed only if the method exists).
 */
class E5dKioskCode {

    static final int RUNS = Integer.getInteger("e5.runs", 100);
    static final String RIGHT = "246813";
    static final long LOCKER = 7L;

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
    final AtomicInteger lookedUp = new AtomicInteger();
    IotService service;

    @SuppressWarnings("unchecked")
    Map<String, Object> kiosk(String code, String ip) throws Exception {
        UnlockWithCodeRequest request = new UnlockWithCodeRequest(LOCKER, code);
        try {
            return (Map<String, Object>) IotService.class.getMethod("unlockWithCode", UnlockWithCodeRequest.class, String.class)
                    .invoke(service, request, ip);
        } catch (NoSuchMethodException before) {
            return service.unlockWithCode(request);
        }
    }

    VerifyPinResponse atBox(long box, String code, String ip) throws Exception {
        try {
            return (VerifyPinResponse) IotService.class.getMethod("verifyAccess", Long.class, String.class, String.class)
                    .invoke(service, box, code, ip);
        } catch (NoSuchMethodException before) {
            return service.verifyAccess(box, code);
        }
    }

    void row(String scenario, int run, int sent, boolean stopped, boolean otherServed) {
        rows.add(String.join(",", scenario, "" + run, "" + sent, "" + lookedUp.get(), stopped ? "1" : "0", otherServed ? "1" : "0"));
    }

    static boolean locked(Object reason) {
        return "E_IOT_PIN_LOCKED".equals(reason);
    }

    /// Another address must still be served while the first one is stopped: a code that does not exist is answered as wrong.
    boolean otherServed(int run) throws Exception {
        return !locked(kiosk("999999", "198.51.100." + run % 250 + "-" + lookedUp.hashCode() + run).get("reasonCode"));
    }

    @Test
    void run() throws Exception {
        HttpServer http = HttpServer.create(new InetSocketAddress("localhost", 0), 0);
        http.setExecutor(Executors.newFixedThreadPool(20));
        http.createContext("/internal/orders/by-access", x -> {
            lookedUp.incrementAndGet();
            byte[] body = "{\"success\":false,\"code\":\"ORDER_NOT_FOUND\",\"message\":\"Order not found for PIN\"}"
                    .getBytes(StandardCharsets.UTF_8);
            x.getResponseHeaders().add("Content-Type", "application/json");
            x.sendResponseHeaders(400, body.length);
            x.getResponseBody().write(body);
            x.close();
        });
        http.start();
        Path db = Files.createTempDirectory("e5d-");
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
                        "--spring.cloud.openfeign.circuitbreaker.enabled=true",
                        "--spring.cloud.openfeign.client.config.order-service.url=http://localhost:" + http.getAddress().getPort(),
                        "--logging.level.root=OFF", "--spring.main.banner-mode=off");
        service = ctx.getBean(IotService.class);

        for (int run = 1; run <= RUNS; run++) {                    // K1: 20 wrong codes in a row at the kiosk
            String ip = "203.0.113.1-" + run;
            lookedUp.set(0);
            boolean stopped = false;
            for (int i = 0; i < 20; i++) {
                stopped = locked(kiosk(String.format("%06d", i), ip).get("reasonCode"));
            }
            boolean served = otherServed(run);
            lookedUp.addAndGet(served ? -1 : 0);
            row("K1 kiosk 20 wrong codes in a row", run, 20, stopped, served);
        }
        for (int run = 1; run <= RUNS; run++) {                    // K2: another box number after every wrong code
            String ip = "203.0.113.2-" + run;
            lookedUp.set(0);
            boolean stopped = false;
            for (int i = 0; i < 20; i++) {
                stopped = locked(atBox(1_000_000L * run + i, String.format("%06d", i), ip).reasonCode());
            }
            boolean served = otherServed(run);
            lookedUp.addAndGet(served ? -1 : 0);
            row("K2 another box number after each code", run, 20, stopped, served);
        }
        ExecutorService pool = Executors.newFixedThreadPool(20);
        for (int run = 1; run <= RUNS; run++) {                    // K3: 20 wrong codes at the same time
            String ip = "203.0.113.3-" + run;
            lookedUp.set(0);
            CountDownLatch go = new CountDownLatch(1);
            List<Future<Object>> all = new ArrayList<>();
            for (int i = 0; i < 20; i++) {
                String code = String.format("%06d", i);
                all.add(pool.submit(() -> {
                    go.await();
                    return kiosk(code, ip).get("reasonCode");
                }));
            }
            go.countDown();
            for (Future<Object> f : all) {
                f.get();
            }
            boolean stopped = locked(kiosk("888888", ip).get("reasonCode"));
            if (!stopped) {                                        // fewer than five of them were checked: use up the rest
                for (int i = 0; i < 5; i++) {
                    stopped = locked(kiosk("88888" + i, ip).get("reasonCode"));
                }
            }
            boolean served = otherServed(run);
            lookedUp.addAndGet(served ? -1 : 0);
            row("K3 20 wrong codes at the same time", run, 20, stopped, served);
        }
        pool.shutdown();
        ctx.close();
        http.stop(0);
        Path out = Path.of(System.getProperty("experiment.results", "target"), System.getProperty("e5.out", "e5d_runs.csv"));
        try (PrintWriter w = new PrintWriter(Files.newBufferedWriter(out))) {
            w.println("scenario,run,wrong_codes_sent,looked_up,stopped,other_address_served");
            rows.forEach(w::println);
        }
        System.out.println("E5D rows " + rows.size() + " -> " + out);
    }
}
