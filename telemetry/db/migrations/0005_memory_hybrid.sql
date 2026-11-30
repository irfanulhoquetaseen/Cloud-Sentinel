-- Apply after 0004. Keep the original RPC available for older application versions.
create or replace function public.search_memory_docs_hybrid(
    q_vec vector, q_terms text[], q_k integer, q_pattern text, q_exclude text[],
    q_provider text, q_model text
) returns table (
    doc_id text, kind text, agent_id text, pattern text, text text,
    fix text, outcome text, created_at text, vector_score double precision,
    keyword_score double precision, score double precision
) language plpgsql stable security invoker as $$
declare
    term_query tsquery;
begin
    if coalesce(q_k, 0) <= 0 or coalesce(cardinality(q_terms), 0) = 0 then
        return;
    end if;
    if exists (select 1 from public.memory_docs d where d.embed_provider=q_provider
        and d.embed_model=q_model and (q_pattern is null or d.pattern=q_pattern)
        and not (d.doc_id = any(coalesce(q_exclude, '{}'::text[])))
        and d.dim <> vector_dims(q_vec)) then
        raise exception 'Embedding dimension mismatch';
    end if;
    select string_agg(query::text, ' | ')::tsquery into term_query
        from (select plainto_tsquery('simple', term) as query
              from unnest(q_terms) term) terms where query::text <> '';
    if term_query is null then
        return;
    end if;

    return query
    with eligible as materialized (
        select d.*,
            case when vector_norm(d.embedding) = 0 or vector_norm(q_vec) = 0 then 0.0
                 else greatest(-1.0, least(1.0, 1.0 - (d.embedding <=> q_vec))) end as sim,
            ts_rank_cd(d.keywords, term_query)::double precision as keyword_rank
        from public.memory_docs d
        where d.embed_provider=q_provider and d.embed_model=q_model
            and (q_pattern is null or d.pattern=q_pattern)
            and not (d.doc_id = any(coalesce(q_exclude, '{}'::text[])))
    ), vector_candidates as (
        select e.doc_id, row_number() over (order by e.sim desc, e.doc_id collate "C") as rank
        from eligible e where e.sim > 0
        order by e.sim desc, e.doc_id collate "C" limit 50
    ), keyword_candidates as (
        select e.doc_id, row_number() over (order by e.keyword_rank desc, e.doc_id collate "C") as rank
        from eligible e where e.keyword_rank > 0
        order by e.keyword_rank desc, e.doc_id collate "C" limit 50
    ), candidates as (
        select v.doc_id from vector_candidates v
        union select k.doc_id from keyword_candidates k
    ), fused as (
        select e.*,
            coalesce(61.0 / (2.0 * (60 + v.rank)), 0.0)
                + coalesce(61.0 / (2.0 * (60 + k.rank)), 0.0) as fused_score
        from candidates c join eligible e on e.doc_id=c.doc_id
        left join vector_candidates v on v.doc_id=e.doc_id
        left join keyword_candidates k on k.doc_id=e.doc_id
    )
    select f.doc_id,f.kind,f.agent_id,f.pattern,f.text,f.fix,f.outcome,f.created_at,
        f.sim::double precision,
        coalesce(f.keyword_rank / nullif((select max(e.keyword_rank) from eligible e), 0), 0.0),
        f.fused_score::double precision
    from fused f
    order by f.fused_score desc, f.doc_id collate "C"
    limit q_k;
end;
$$;
revoke execute on function public.search_memory_docs_hybrid(vector,text[],integer,text,text[],text,text)
    from public, anon, authenticated;
grant execute on function public.search_memory_docs_hybrid(vector,text[],integer,text,text[],text,text)
    to service_role;
