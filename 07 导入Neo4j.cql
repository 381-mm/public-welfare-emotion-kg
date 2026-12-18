// 公益图文情感知识图谱：Neo4j 导入脚本
// 前置：把 kg_nodes.csv、kg_relations.csv 放入当前 Neo4j 数据库的 import 目录。
// 预期数据：节点 283 个，关系 3720 条。

// 1. 重复导入前清空旧数据；首次导入可跳过本段。
MATCH (n) DETACH DELETE n;

// 2. 为节点 ID 建立唯一约束，避免重复导入同一实体。
CREATE CONSTRAINT entity_id_unique IF NOT EXISTS
FOR (n:Entity) REQUIRE n.id IS UNIQUE;

// 3. 导入节点：原始 :LABEL 先保存到 n.label 属性。
LOAD CSV WITH HEADERS FROM 'file:///kg_nodes.csv' AS row
MERGE (n:Entity {id: row[':ID']})
SET n.name = row.name,
    n.label = row[':LABEL'],
    n.theme = row.theme,
    n.source = row.source,
    n.sourceUrl = row.source_url,
    n.imageUrl = row.image_url,
    n.keywords = row.keywords,
    n.emotions = row.emotions,
    n.description = row.description;

// 4. 导入关系：原始 :TYPE 保存到 r.relType 属性。
LOAD CSV WITH HEADERS FROM 'file:///kg_relations.csv' AS row
MATCH (a:Entity {id: row[':START_ID']})
MATCH (b:Entity {id: row[':END_ID']})
MERGE (a)-[r:RELATED {relType: row[':TYPE']}]->(b);

// 5. 校验：节点类型分布，预期为 主题 3、叙事关键词 22、情绪标签 18、素材条目 240。
MATCH (n:Entity)
RETURN n.label AS 节点类型, count(n) AS 数量
ORDER BY 数量 DESC;

// 6. 校验：关系类型分布，预期为六种关系。
MATCH ()-[r:RELATED]->()
RETURN r.relType AS 关系类型, count(r) AS 数量
ORDER BY 数量 DESC;

// 7. 预览：主题—素材—情绪 的三元组链路。
MATCH (t:Entity {label: '主题'})-[:RELATED {relType: 'HAS_MATERIAL'}]->(m:Entity {label: '素材条目'})-[:RELATED {relType: 'EVOKES_EMOTION'}]->(e:Entity {label: '情绪标签'})
RETURN t.name AS 主题, m.name AS 素材条目, e.name AS 情绪标签
LIMIT 25;

// 命令行批量导入方式（Neo4j 已停止、数据库为空时使用，可保留真实节点标签和关系类型）：
// Windows: bin\neo4j-admin database import full --database=public_welfare --nodes=import\kg_nodes.csv --relationships=import\kg_relations.csv --overwrite-destination
// Mac/Linux: ./bin/neo4j-admin database import full --database=public_welfare --nodes=import/kg_nodes.csv --relationships=import/kg_relations.csv --overwrite-destination
