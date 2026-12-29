UPDATE ice.silver.large_orders SET verified=true,total_quantity=total_quantity+1;
SELECT 'updated',count(*),sum(total_quantity) FROM ice.silver.large_orders;
SELECT 'previous',count(*),sum(total_quantity) FROM ice.silver.large_orders FOR VERSION AS OF {snap};
ALTER TABLE ice.silver.large_orders EXECUTE rollback_to_snapshot(snapshot_id => {snap});
SELECT 'restored',count(*),sum(total_quantity) FROM ice.silver.large_orders;
