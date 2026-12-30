/**
 * 量成列的行有没有留缝（U-103）。在页面里运行，返回间距不足的相邻两行；空数组才算通过。
 * 用法：page.addScriptTag({ path: 'scripts/row-gaps.js' }) 后 page.evaluate(() => rowGaps('[role=tree]', '[role=treeitem]'))
 * 每一种列表、树、表格都各量一次，先把分组全部展开；行选择器要包含父行和子行。
 */
globalThis.rowGaps = (list, row, least = 4) => [...document.querySelectorAll(list)].flatMap(box => {
  const rows = [...box.querySelectorAll(row)].map(node => [node, node.getBoundingClientRect()]).filter(([, at]) => at.height).sort((a, b) => a[1].top - b[1].top)
  return rows.slice(1).flatMap(([node, at], index) => {
    const [before, above] = rows[index], gap = at.top - above.bottom
    // 同一排里左右并列的不算。
    if (at.right <= above.left || at.left >= above.right || at.top < above.top + 1) return []
    return gap < least - .1 ? [{ above: before.textContent.trim().slice(0, 20), below: node.textContent.trim().slice(0, 20), gap: +gap.toFixed(1) }] : []
  })
})
