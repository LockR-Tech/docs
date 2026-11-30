"""Candidate fix of C4, applied to the temporary backend copy only (used by run_java.sh, never by the product): one
transaction-scoped lock per bank transaction id, and events published after commit (the unique index itself is created
by the experiment, -De4.unique=true). The gaps of the PIN rule (C5) are fixed in the product itself.
"""
import sys
from pathlib import Path

root = Path(sys.argv[1])
PAY = root / "payment-service/src/main/java/com/huynqb/laundrylocker/payment"


def edit(path, *pairs):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    for old, new in pairs:
        if text.count(old) != 1:
            raise SystemExit(f"{path.name}: expected exactly one match, found {text.count(old)}:\n{old}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- C4
edit(PAY / "repository/PaymentRepository.java",
     ("    List<PaymentRecord> findByContentContaining(String content);\n",
      "    List<PaymentRecord> findByContentContaining(String content);\n\n"
      "    /// Copies of one bank transaction are handled one after another (released at commit or rollback).\n"
      "    @org.springframework.data.jpa.repository.Query(nativeQuery = true,\n"
      "            value = \"SELECT CAST(pg_advisory_xact_lock(hashtextextended(:txn, 0)) AS text)\")\n"
      "    String lockBankTransaction(@org.springframework.data.repository.query.Param(\"txn\") String txn);\n"))
edit(PAY / "service/PaymentService.java",
     ("        if (bankTxn != null) {\n            PaymentRecord seen = repository.findFirstByReferenceTransactionId(bankTxn).orElse(null);\n",
      "        if (bankTxn != null) {\n            repository.lockBankTransaction(bankTxn);\n"
      "            PaymentRecord seen = repository.findFirstByReferenceTransactionId(bankTxn).orElse(null);\n"),
     ("    private void publish(String eventName, PaymentRecord payment) {\n        try {\n"
      "            rabbitTemplate.convertAndSend(\n                    DomainEventNames.EXCHANGE,\n                    eventName,\n"
      "                    DomainEvent.of(eventName, \"payment-service\", eventPayload(payment)));\n"
      "        } catch (AmqpException ex) {\n"
      "            log.warn(\"Could not publish {} for payment {}: {}\", eventName, payment.getId(), ex.getMessage());\n"
      "        }\n    }\n",
      "    private void publish(String eventName, PaymentRecord payment) {\n"
      "        Map<String, Object> payload = eventPayload(payment);\n"
      "        Long paymentId = payment.getId();\n"
      "        Runnable send = () -> {\n            try {\n"
      "                rabbitTemplate.convertAndSend(DomainEventNames.EXCHANGE, eventName,\n"
      "                        DomainEvent.of(eventName, \"payment-service\", payload));\n"
      "            } catch (AmqpException ex) {\n"
      "                log.warn(\"Could not publish {} for payment {}: {}\", eventName, paymentId, ex.getMessage());\n"
      "            }\n        };\n"
      "        if (org.springframework.transaction.support.TransactionSynchronizationManager.isSynchronizationActive()) {\n"
      "            org.springframework.transaction.support.TransactionSynchronizationManager.registerSynchronization(\n"
      "                    new org.springframework.transaction.support.TransactionSynchronization() {\n"
      "                        @Override\n                        public void afterCommit() {\n                            send.run();\n"
      "                        }\n                    });\n"
      "        } else {\n            send.run();\n        }\n    }\n"))

print("candidate fix of C4 applied to", root)
