-- The waste calendar repeats a few hundred addresses in tens of thousands of
-- dates. Resolve each address once and share its readings, instead of running
-- two measurement lookups for every date (more than an hour per publication).
-- Requires 20261103_core_storage.sql. Replaces one function; stores no data.
CREATE OR REPLACE FUNCTION mirror_coordinate_publication(p_row collected_datasets)
RETURNS VOID LANGUAGE plpgsql AS $$
DECLARE template_value JSONB; source_data JSONB; positions BIGINT[]; firsts BIGINT[];
BEGIN
    IF NOT is_coordinate_publication(p_row.dataset) THEN RETURN; END IF;
    INSERT INTO measurement_publications VALUES(p_row.dataset,p_row.payload_sha256,p_row.source_updated_at,p_row.data)
    ON CONFLICT(dataset) DO UPDATE SET payload_sha256=EXCLUDED.payload_sha256,
        source_updated_at=EXCLUDED.source_updated_at,template=EXCLUDED.template;
    DELETE FROM measurement_publication_cells WHERE dataset=p_row.dataset;
    source_data:=p_row.data;
    p_row.data:=NULL;
    IF p_row.dataset='waste/calendar' AND jsonb_typeof(source_data)='array' AND NOT EXISTS(
        SELECT 1 FROM jsonb_array_elements(source_data) e
        WHERE jsonb_typeof(e)<>'object' OR NOT e ?& ARRAY['latitude','longitude','street'] OR e ?| ARRAY['id','properties','type']
            OR EXISTS(SELECT 1 FROM jsonb_each(CASE WHEN jsonb_typeof(e)='object' THEN e ELSE '{}' END) f
                WHERE jsonb_typeof(f.value) IN('object','array'))
    ) THEN
        -- Conflicting coordinates of one address stay separate representatives.
        SELECT array_agg(i ORDER BY i),array_agg(first_i ORDER BY i),
            jsonb_agg(value||'{"latitude":null,"longitude":null}' ORDER BY i)
        INTO positions,firsts,template_value
        FROM (SELECT value,ordinality-1 AS i,min(ordinality-1) OVER(PARTITION BY value->'municipality',
                value->'street',value->'house_number',value->'latitude',value->'longitude') AS first_i
            FROM jsonb_array_elements(source_data) WITH ORDINALITY) numbered;
        PERFORM normalize_inventory_coordinates(source_data->i::integer,p_row,ARRAY[i::text])
        FROM unnest(positions,firsts) AS pair(i,first_i) WHERE i=first_i ORDER BY i;
        INSERT INTO measurement_publication_cells
        SELECT c.dataset,ARRAY[pair.i::text,c.path[2]],c.measurement_id,c.observed_at
        FROM unnest(positions,firsts) AS pair(i,first_i)
        JOIN measurement_publication_cells c ON c.dataset=p_row.dataset AND c.path[1]=pair.first_i::text
        WHERE pair.i<>pair.first_i;
        template_value:=COALESCE(template_value,'[]');
    ELSE
        template_value:=normalize_inventory_coordinates(source_data,p_row,ARRAY[]::TEXT[]);
    END IF;
    UPDATE measurement_publications SET template=template_value WHERE dataset=p_row.dataset;
END $$;
