import { useEffect, useState } from "react"

const COLUMN_WIDTH_PX = 440
const MIN_COLUMNS = 2

const countColumns = () => Math.max(MIN_COLUMNS, Math.floor(window.innerWidth / COLUMN_WIDTH_PX))

export function useColumnCount(): number {
  const [columnCount, setColumnCount] = useState(countColumns)

  useEffect(() => {
    const update = () => setColumnCount(countColumns())
    window.addEventListener("resize", update)
    return () => window.removeEventListener("resize", update)
  }, [])

  return columnCount
}
