-- Prove each expired cache row with a key lookup. A few sparse old rows used to
-- span months, so the range join read most of the history, exceeded the job's
-- two-minute limit and kept the rows locked against the running collectors.
-- Requires 20261103_core_storage.sql. Replaces one function; stores no data.
CREATE OR REPLACE FUNCTION expire_observation_cache(p_table REGCLASS,p_keep_head BOOLEAN DEFAULT FALSE)
RETURNS BIGINT LANGUAGE plpgsql SET extra_float_digits=3 SET plan_cache_mode=force_custom_plan AS $$
DECLARE item RECORD; removed BIGINT; head_filter TEXT:='';
    sensors TEXT[]:='{}'; metrics TEXT[]:='{}'; times TIMESTAMPTZ[]:='{}'; amounts DOUBLE PRECISION[]:='{}';
BEGIN
 IF p_table NOT IN('smartcity_observations'::regclass,'nextbike_observations'::regclass) THEN
   RAISE EXCEPTION 'Unsupported observation cache';
 END IF;
 IF p_keep_head THEN
   head_filter:=format(' AND o.observed_at<(SELECT newer.observed_at FROM %s newer WHERE newer.sensor_id=o.sensor_id AND newer.metric=o.metric ORDER BY newer.observed_at DESC LIMIT 1)',p_table);
 END IF;
 FOR item IN EXECUTE format($query$
   SELECT o.sensor_id,o.metric,o.observed_at,o.value,a.ids FROM %s o
   JOIN (SELECT sensor_id,metric,array_agg(measurement_id) AS ids FROM core_sensor_aliases GROUP BY 1,2) a
     USING(sensor_id,metric)
   WHERE o.observed_at<NOW()-INTERVAL '7 days'%s ORDER BY o.observed_at LIMIT 5000
 $query$,p_table,head_filter) LOOP
   IF EXISTS(SELECT 1 FROM readings r WHERE r.measurement_id=ANY(item.ids) AND r.observed_at=item.observed_at
       AND r.quality='valid' AND r.value=legacy_numeric(item.value)) THEN
     sensors:=sensors||item.sensor_id::text; metrics:=metrics||item.metric::text;
     times:=times||item.observed_at; amounts:=amounts||item.value::double precision;
   END IF;
 END LOOP;
 -- Lock only proven rows, and only those no collector is using right now.
 EXECUTE format($query$
   WITH proven AS MATERIALIZED (
     SELECT o.sensor_id,o.metric,o.observed_at FROM %1$s o
     JOIN unnest($1,$2,$3,$4) AS p(sensor_id,metric,observed_at,value)
       ON o.sensor_id=p.sensor_id AND o.metric=p.metric AND o.observed_at=p.observed_at AND o.value=p.value
     FOR UPDATE OF o SKIP LOCKED
   ) DELETE FROM %1$s o USING proven p
   WHERE o.sensor_id=p.sensor_id AND o.metric=p.metric AND o.observed_at=p.observed_at
 $query$,p_table) USING sensors,metrics,times,amounts;
 GET DIAGNOSTICS removed=ROW_COUNT;
 RETURN removed;
END $$;
