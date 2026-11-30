package com.huynqb.laundrylocker.payment.experiment;

import com.huynqb.laundrylocker.common.dto.ApiResponse;
import com.huynqb.laundrylocker.common.dto.OrderSummary;
import com.huynqb.laundrylocker.common.event.DomainEventNames;
import com.huynqb.laundrylocker.payment.client.NotificationClient;
import com.huynqb.laundrylocker.payment.client.OrderClient;
import com.huynqb.laundrylocker.payment.model.AdminDataChangeListener;
import com.huynqb.laundrylocker.payment.model.PaymentRecord;
import com.huynqb.laundrylocker.payment.repository.PaymentRepository;
import com.huynqb.laundrylocker.payment.service.PaymentService;
import com.huynqb.laundrylocker.payment.service.SepayService;
import com.huynqb.laundrylocker.payment.settings.PaymentRules;
import com.huynqb.laundrylocker.payment.settings.TestPaymentRules;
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
import org.springframework.context.annotation.Import;
import org.springframework.data.jpa.repository.config.EnableJpaRepositories;
import org.springframework.test.util.ReflectionTestUtils;

import java.io.PrintWriter;
import java.math.BigDecimal;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.ArgumentMatchers.anyString;

/**
 * E4 (challenge C4): real PaymentService + SepayService + JPA repositories on a database; order-service, RabbitMQ and
 * notification-service are stubbed. Counts money, records and PAYMENT_COMPLETED events per bank transaction.
 * Run by ../run_java.sh; results in ../results/ under -De4.out; -De4.unique=true adds a unique index on the bank
 * transaction id first.
 */
class E4WebhookExperiment {

    static final String API_KEY = "lab-key-not-a-secret";
    static final int RUNS = Integer.getInteger("e4.runs", 30);
    static final boolean UNIQUE = Boolean.getBoolean("e4.unique");
    static final BigDecimal PRICE = new BigDecimal("20000");
    static final AtomicLong ORDER = new AtomicLong(1000);
    static final AtomicLong TXN = new AtomicLong(1);
    /** orderId -> number of PAYMENT_COMPLETED events published. */
    static final Map<Long, AtomicInteger> EVENTS = new ConcurrentHashMap<>();

    @SpringBootConfiguration
    @EnableAutoConfiguration
    @EntityScan("com.huynqb.laundrylocker.payment.model")
    @EnableJpaRepositories("com.huynqb.laundrylocker.payment.repository")
    @Import({PaymentService.class, SepayService.class, AdminDataChangeListener.class})
    static class Config {
        @Bean
        RabbitTemplate rabbitTemplate() {
            RabbitTemplate mock = Mockito.mock(RabbitTemplate.class);
            Mockito.doAnswer(call -> {
                if (DomainEventNames.PAYMENT_COMPLETED.equals(call.getArgument(1))) {
                    Map<?, ?> payload = (Map<?, ?>) ReflectionTestUtils.invokeMethod((Object) call.getArgument(2), "payload");
                    EVENTS.computeIfAbsent((Long) payload.get("orderId"), k -> new AtomicInteger()).incrementAndGet();
                }
                return null;
            }).when(mock).convertAndSend(anyString(), anyString(), any(Object.class));
            return mock;
        }

        @Bean
        OrderClient orderClient() {
            OrderClient mock = Mockito.mock(OrderClient.class);
            Mockito.when(mock.getOrder(anyLong())).thenAnswer(call -> ApiResponse.ok(
                    new OrderSummary(call.getArgument(0), 42L, "INITIALIZED", PRICE, "SEND")));
            return mock;
        }

        @Bean
        NotificationClient notificationClient() {
            return Mockito.mock(NotificationClient.class);
        }

        @Bean
        PaymentRules paymentRules() {
            return TestPaymentRules.defaults();
        }
    }

    static ConfigurableApplicationContext start(String url) {
        ConfigurableApplicationContext ctx = new SpringApplicationBuilder(Config.class)
                .web(WebApplicationType.NONE)
                .run("--spring.datasource.url=" + url,
                        "--spring.datasource.username=" + System.getProperty("e4.db.user", "sa"),
                        "--spring.datasource.password=" + System.getProperty("e4.db.password", ""),
                        "--spring.datasource.hikari.maximum-pool-size=20",
                        "--spring.jpa.hibernate.ddl-auto=update",
                        "--spring.jpa.properties.hibernate.hbm2ddl.create_namespaces=true",
                        "--spring.flyway.enabled=false", "--eureka.client.enabled=false",
                        "--spring.cloud.discovery.enabled=false",
                        "--logging.level.root=OFF", "--spring.main.banner-mode=off");
        ReflectionTestUtils.setField(ctx.getBean(SepayService.class), "apiKey", API_KEY);
        if (UNIQUE) {                                        // variant: the constraint the payment provider recommends
            ctx.getBean(org.springframework.jdbc.core.JdbcTemplate.class).execute(
                    "CREATE UNIQUE INDEX IF NOT EXISTS ux_payments_bank_txn"
                            + " ON payment_schema.payments (reference_transaction_id)");
        }
        return ctx;
    }

    static Map<String, Object> body(long orderId, String bankTxn) {
        Map<String, Object> b = new HashMap<>();
        b.put("id", TXN.get());
        b.put("gateway", "LAB");
        b.put("transferType", "in");
        b.put("transferAmount", PRICE);
        b.put("content", "PAY-" + orderId + " chuyen khoan");
        b.put("referenceCode", bankTxn);
        return b;
    }

    record Call(boolean ok, String error, double ms) {
    }

    static Call send(PaymentService s, Map<String, Object> body, String key) {
        long t = System.nanoTime();
        try {
            s.handleSepayWebhook(body, "Apikey " + key);
            return new Call(true, "", (System.nanoTime() - t) / 1e6);
        } catch (Throwable e) {
            Throwable root = e;
            while (root.getCause() != null) {
                root = root.getCause();
            }
            return new Call(false, e.getClass().getSimpleName() + "/" + root.getClass().getSimpleName(),
                    (System.nanoTime() - t) / 1e6);
        }
    }

    static List<Call> together(PaymentService s, List<Map<String, Object>> bodies) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(bodies.size());
        CountDownLatch go = new CountDownLatch(1);
        List<Future<Call>> futures = new ArrayList<>();
        for (Map<String, Object> b : bodies) {
            futures.add(pool.submit(() -> {
                go.await();
                return send(s, b, API_KEY);
            }));
        }
        go.countDown();
        List<Call> out = new ArrayList<>();
        for (Future<Call> f : futures) {
            out.add(f.get());
        }
        pool.shutdown();
        return out;
    }

    static void pending(PaymentRepository repo, long orderId) {
        PaymentRecord p = new PaymentRecord();
        p.setOrderId(orderId);
        p.setUserId(42L);
        p.setAmount(PRICE);
        p.setMethod("SEPAY");
        p.setStatus("PENDING");
        p.setReferenceId("PAY-" + orderId);
        repo.save(p);
    }

    final List<String> rows = new ArrayList<>();

    void row(String scenario, int run, PaymentRepository repo, long orderId, List<Call> calls, int expected) {
        List<PaymentRecord> done = repo.findByOrderId(orderId).stream()
                .filter(p -> "COMPLETED".equals(p.getStatus())).toList();
        BigDecimal money = done.stream().map(PaymentRecord::getAmount).reduce(BigDecimal.ZERO, BigDecimal::add);
        int events = EVENTS.getOrDefault(orderId, new AtomicInteger()).get();
        long errors = calls.stream().filter(c -> !c.ok()).count();
        double max = calls.stream().mapToDouble(Call::ms).max().orElse(0);
        double mean = calls.stream().mapToDouble(Call::ms).average().orElse(0);
        String kinds = calls.stream().filter(c -> !c.ok()).map(Call::error).distinct().sorted()
                .reduce((a, b) -> a + "+" + b).orElse("");
        rows.add(String.join(",", scenario, "" + run, "" + calls.size(), "" + expected, "" + done.size(),
                money.stripTrailingZeros().toPlainString(),
                PRICE.multiply(BigDecimal.valueOf(expected)).toPlainString(),
                "" + Math.max(0, done.size() - expected), "" + events, "" + Math.max(0, events - expected),
                "" + errors, kinds, String.format(Locale.ROOT, "%.3f,%.3f", mean, max)));
    }

    @Test
    void run() throws Exception {
        Path db = Files.createTempDirectory("e4-");
        String url = System.getProperty("e4.db.url", "jdbc:h2:file:" + db.resolve("payments").toString().replace('\\', '/')
                + ";MODE=PostgreSQL;LOCK_TIMEOUT=10000");
        ConfigurableApplicationContext ctx = start(url);
        PaymentService s = ctx.getBean(PaymentService.class);
        PaymentRepository repo = ctx.getBean(PaymentRepository.class);

        for (int i = 0; i < 50; i++) {                       // warm-up, not recorded
            long o = ORDER.incrementAndGet();
            pending(repo, o);
            send(s, body(o, "WARM" + TXN.incrementAndGet()), API_KEY);
        }
        Map<Integer, Map<String, Object>> kept = new HashMap<>();
        Map<Integer, Long> keptOrder = new HashMap<>();
        for (int run = 1; run <= RUNS; run++) {
            long o = ORDER.incrementAndGet();
            pending(repo, o);
            Map<String, Object> b = body(o, "FT" + TXN.incrementAndGet());
            row("W1 one valid webhook", run, repo, o, List.of(send(s, b, API_KEY)), 1);

            o = ORDER.incrementAndGet();
            pending(repo, o);
            b = body(o, "FT" + TXN.incrementAndGet());
            List<Call> calls = new ArrayList<>();
            for (int k = 0; k < 5; k++) {
                calls.add(send(s, b, API_KEY));
            }
            row("W2 same webhook 5 times in sequence", run, repo, o, calls, 1);
            kept.put(run, b);
            keptOrder.put(run, o);

            o = ORDER.incrementAndGet();
            pending(repo, o);
            b = body(o, "FT" + TXN.incrementAndGet());
            row("W3 same webhook 5 times at once (record exists)", run, repo, o, together(s, Collections.nCopies(5, b)), 1);

            o = ORDER.incrementAndGet();
            b = body(o, "FT" + TXN.incrementAndGet());
            row("W4 same webhook 5 times at once (no record yet)", run, repo, o, together(s, Collections.nCopies(5, b)), 1);

            o = ORDER.incrementAndGet();
            pending(repo, o);
            row("W6 wrong API key", run, repo, o, List.of(send(s, body(o, "FT" + TXN.incrementAndGet()), "wrong")), 0);

            o = ORDER.incrementAndGet();
            pending(repo, o);
            Map<String, Object> noRef = body(o, "FT" + TXN.incrementAndGet());
            noRef.put("content", "chuyen tien an trua");
            row("W7 no order reference in the content", run, repo, o, List.of(send(s, noRef, API_KEY)), 0);

            o = ORDER.incrementAndGet();
            pending(repo, o);
            row("W8 two different transfers for one order", run, repo, o, List.of(
                    send(s, body(o, "FT" + TXN.incrementAndGet()), API_KEY),
                    send(s, body(o, "FT" + TXN.incrementAndGet()), API_KEY)), 2);
        }
        long o = ORDER.incrementAndGet();
        pending(repo, o);
        Map<String, Object> b = body(o, "FT" + TXN.incrementAndGet());
        List<Call> replay = new ArrayList<>();
        for (int k = 0; k < 101; k++) {
            replay.add(send(s, b, API_KEY));
        }
        row("W9 100 replays of one webhook (N4)", 1, repo, o, replay, 1);

        ctx.close();                                         // service restart: a new context on the same database
        ctx = start(url);
        s = ctx.getBean(PaymentService.class);
        repo = ctx.getBean(PaymentRepository.class);
        for (int run = 1; run <= RUNS; run++) {
            row("W5 webhook retried after a service restart", run, repo, keptOrder.get(run),
                    List.of(send(s, kept.get(run), API_KEY)), 1);
        }
        ctx.close();

        Path out = Path.of(System.getProperty("experiment.results", "target"));
        try (PrintWriter w = new PrintWriter(out.resolve(System.getProperty("e4.out", "e4_runs.csv")).toFile(), "UTF-8")) {
            w.println("scenario,run,requests,expected_transactions,completed_records,money_recorded,money_expected,"
                    + "duplicate_records,completed_events,duplicate_events,errors,error_kinds,mean_ms,max_ms");
            rows.forEach(w::println);
        }
    }
}
