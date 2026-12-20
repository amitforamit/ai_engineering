# H. Streaming and late data ★★★

[← Question bank](../02-question-bank.md) · Concepts: [01 §6–7](../01-concepts-cheatsheet.md#6-streaming) · Drill: [04_late_data.py](../drills/04_late_data.py) · Kafka practice: `I:\Learning\Apache-Kafka-Series-LearnApacheKafkaforBeginnersv3`

---

### H1. How do you handle late-arriving or out-of-order data in a time-series pipeline? ★★★

**Short answer:** there are three tools for three situations. **Watermarks** decide how long a streaming window waits for late events. **Rolling lookback** in batch recomputes the last N days on every run, using idempotent writes. A **bitemporal model** records both when something happened and when we learned about it, for audits.

**Example: one late event, three treatments.** A sale with `event_time` Monday 23:50 arrives on Tuesday at 09:00.
- **Streaming with a 12-hour watermark:** Monday's windows stay open until the watermark passes, so the event is counted in Monday's window. With a 1-hour watermark it would be dropped (and should be logged).
- **Daily batch with a 3-day lookback:** Tuesday's run recomputes Sun–Tue from deduplicated events and *replaces* those days. Monday's total now includes the sale, counted once. [Drill 4](../drills/04_late_data.py) shows the naive approach reporting 30 and the lookback reporting the correct 70.
- **Bitemporal:** the row stores `event_time = Mon 23:50` and `loaded_at = Tue 09:00`. "Monday revenue as reported Monday night" filters on `loaded_at`; "Monday revenue as we know it now" doesn't.

**How to choose N or the watermark:** *measure* lateness. Compute `loaded_at − event_time` over a month and use about the 99th percentile. Agree with the business what happens to data later than that (a correction job, or accepting a small loss).

---

### H2. How do you handle late-arriving data in Databricks specifically? ★★

**Short answer:** in Structured Streaming / Lakeflow, use `withWatermark` with windowed aggregations or deduplication. For CDC feeds, `apply_changes` with `sequence_by` applies changes in event order even when they arrive out of order. In batch, use a lookback `MERGE` / `replaceWhere`.

**Example: streaming aggregation:**
```python
from pyspark.sql import functions as F
(spark.readStream.table("bronze_payments")
   .withWatermark("event_time", "2 hours")
   .groupBy(F.window("event_time", "15 minutes"), "merchant_id")
   .agg(F.sum("amount").alias("total"))
 .writeStream.outputMode("append")      # each window written once, after the watermark passes
   .option("checkpointLocation", ".../_chk/payments_15m")
   .toTable("silver_payments_15m"))
```
**Example: out-of-order CDC:** a price update for 1 June arrives after the one for 5 June. With `apply_changes(..., sequence_by="effective_date")`, the SCD2 history is still built in date order, not arrival order.

---

### H3. How would you build a near real-time ingestion system for millions of events per minute? ★★

**Short answer:** a partitioned message bus (Kafka / Event Hubs) to absorb the load, a streaming engine (Structured Streaming / Lakeflow) writing to Delta Bronze with checkpoints, then Silver and Gold layers. Scale by partitions, and monitor consumer lag end to end.

**Capacity sketch:** 3M events/minute = 50,000 events/second. At about 1 KB each, that's ~50 MB/s and ~4.3 TB/day.
- **Kafka topic:** 64 partitions (≈800 events/s each, leaving headroom), keyed by `user_id` for per-user ordering, replication factor 3, 7-day retention for replay.
- **Processing:** a stream reading with `maxOffsetsPerTrigger` to bound micro-batches, writing to Bronze every ~30 seconds with checkpoints (restarts resume from the exact offsets).
- **Silver:** dedupe by `event_id` within the watermark, parse and validate. **Gold:** windowed aggregates for dashboards.
- **Storage:** Delta with auto-compaction (streaming creates small files), clustered by `event_date`.
- **Operations:** alert on consumer lag above 2 minutes, autoscale the streaming cluster, send poison messages to a dead-letter table.

Full worked design: [06 design 1](../06-system-design.md#design-1-real-time-pipeline-for-millions-of-financial-transactions).

---

### H4. How do you decide between Kafka, Kinesis and Pub/Sub for streaming ingestion? ★

**Short answer:** mostly by the cloud you're on and how much you want to manage. Kafka is portable, has the richest ecosystem, and supports long retention and replay. Kinesis is AWS-native and simple, with shard-based scaling. Pub/Sub is GCP-native and fully serverless, with no partitions to manage.

| | Kafka (incl. Confluent, MSK, Event Hubs Kafka API) | Kinesis Data Streams | Pub/Sub |
|---|---|---|---|
| Scaling unit | Partitions | Shards (1 MB/s in each) | Automatic |
| Ordering | Per partition | Per shard | Per ordering key (opt-in) |
| Replay | Long retention, compacted topics | Up to 365 days | Seek to a timestamp or snapshot |
| Ecosystem | Kafka Connect, Schema Registry, ksqlDB | AWS-native integrations | GCP-native integrations |
| Ops effort | Higher (unless managed) | Low | Lowest |

**Example answer:** "On Azure with Databricks, I'd use Event Hubs through its Kafka-compatible endpoint, so Spark uses the standard Kafka connector and we could move to Confluent later without changing code."

---

### H5. You're getting delayed Kafka messages. What's your troubleshooting approach? ★

**Short answer:** first locate the delay: producer, broker, or consumer. Consumer lag per partition tells you which. Then check processing speed against arrival rate, partition skew, rebalances, and broker health.

**Step by step:**
1. **Consumer lag per partition** (`kafka-consumer-groups --describe`, or the streaming query's progress metrics). Lag growing on **all** partitions means the consumer is too slow. Lag on **one** partition means skew or a stuck consumer.
2. **Processing time vs trigger interval:** if each micro-batch takes 45 seconds with a 30-second trigger, the stream can never catch up. Fix the slow transformation, add executors, or raise the partition count.
3. **Rebalances:** consumers repeatedly joining and leaving (for example, because processing exceeds `max.poll.interval.ms`) stop consumption each time.
4. **Hot partition:** one key (a huge merchant) floods one partition. Re-key, or add a suffix to spread it.
5. **Broker and producer side:** under-replicated partitions, disk or network saturation, or producers batching with a high `linger.ms` and retrying.

**Example:** lag rose only on partition 7. Its key was a big merchant's ID whose volume had tripled during a sale. A composite key (`merchant_id + hash(order_id) % 8`) spread it out, and lag cleared in 20 minutes.

---

### H6. How do you handle duplicates in a streaming pipeline? ★★

**Short answer:** most sources deliver at least once, so expect duplicates. Deduplicate by a unique event ID, either in the stream within a watermark, or at the sink with an idempotent `MERGE`.

**Example:**
```python
# In-stream: keep the first copy of each event_id seen within 1 hour
deduped = (events
  .withWatermark("event_time", "1 hour")
  .dropDuplicatesWithinWatermark(["event_id"]))

# At the sink: foreachBatch + MERGE makes replays harmless
def upsert(batch_df, batch_id):
    batch_df.createOrReplaceTempView("b")
    batch_df.sparkSession.sql("""
      MERGE INTO silver_events t USING b s ON t.event_id = s.event_id
      WHEN NOT MATCHED THEN INSERT *""")

events.writeStream.foreachBatch(upsert).option("checkpointLocation", ".../_chk/events").start()
```
**Why both:** in-stream deduplication only remembers IDs for the watermark period (to bound memory). The sink MERGE catches anything older, and reprocessing after a failure.
