/**
 * Loon Generic Script - 节点纯净度详情 (IPPure)
 * Loon 3.5.1+ / 3.5.4 Build 1028
 * 从 Loon 的节点菜单手动运行。
 */
(function () {
  var env = typeof $environment === "undefined" ? {} : $environment;
  var params = env.params || {};
  var nodeName = params.node || "";
  var nodeInfo = params.nodeInfo || null;

  // 兼容 nodeInfo 可能为字符串或对象的情况
  if (!nodeName && typeof nodeInfo === "string") nodeName = nodeInfo;
  if (!nodeName && nodeInfo && typeof nodeInfo === "object") {
    nodeName = nodeInfo.name || nodeInfo.node || nodeInfo.tag || "";
  }

  function finish(title, content) {
    $done({ title: title, content: content });
  }

  if (!nodeName) {
    finish("节点纯净度详情", "未取得节点名称。请从 Loon 的具体节点菜单运行本通用脚本。\n入口参数：" + JSON.stringify(params));
    return;
  }

  $httpClient.get({
    url: "https://my.ippure.com/v1/info",
    timeout: 20000,
    node: nodeName,
    headers: {
      "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1",
      "Accept": "application/json"
    }
  }, function (error, response, body) {
    if (error) {
      finish("IPPure 查询失败", "节点：" + nodeName + "\n错误：" + String(error));
      return;
    }
    if (!response || response.status < 200 || response.status >= 300) {
      finish("IPPure 查询失败", "节点：" + nodeName + "\nHTTP 状态：" + (response ? response.status : "无响应"));
      return;
    }

    var data;
    try {
      data = JSON.parse(body);
    } catch (e) {
      finish("IPPure 返回异常", "响应不是有效 JSON。\n" + String(e));
      return;
    }

    var scoreNumber = Number(data.fraudScore);
    var score = Number.isFinite(scoreNumber) ? scoreNumber : null;
    var risk = score === null ? "未知" :
      score <= 25 ? "低风险" :
      score <= 50 ? "中风险" :
      score <= 75 ? "高风险" : "极高风险";

    var location = [];
    if (data.countryCode) location.push(data.countryCode);
    if (data.region) location.push(data.region);
    if (data.city) location.push(data.city);

    var networkType = data.isResidential === true ? "住宅网络" :
      data.isResidential === false ? "非住宅网络/数据中心" : "未知";

    var lines = [
      "IP：" + (data.ip || "N/A"),
      "ISP：" + (data.asOrganization || "N/A"),
      "ASN：" + (data.asn ? "AS" + data.asn : "N/A"),
      "位置：" + (location.length ? location.join(" / ") : "N/A"),
      "类型：" + networkType,
      "欺诈分数：" + (score === null ? "N/A" : score + " / 100"),
      "风险等级：" + risk,
      "节点：" + nodeName
    ];
    finish("🔎 IPPure 节点详情", lines.join("\n"));
  });
})();
