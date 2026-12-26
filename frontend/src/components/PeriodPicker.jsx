const MONTHS = [
  "Січень", "Лютий", "Березень", "Квітень", "Травень", "Червень",
  "Липень", "Серпень", "Вересень", "Жовтень", "Листопад", "Грудень",
];

export default function PeriodPicker({ period, onChange }) {
  return (
    <div className="row">
      <label>
        Рік
        <input
          type="number"
          value={period.year}
          placeholder="усі"
          onChange={(e) => onChange({ ...period, year: e.target.value })}
        />
      </label>
      <label>
        Місяць
        <select
          value={period.month}
          onChange={(e) => onChange({ ...period, month: e.target.value })}
        >
          <option value="">Усі місяці</option>
          {MONTHS.map((name, i) => (
            <option key={i + 1} value={i + 1}>{name}</option>
          ))}
        </select>
      </label>
    </div>
  );
}