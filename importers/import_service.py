def choose_importer(file_path, source='mono'):
    match source:
        case 'mono':
            if file_path.endswith('.csv'):
                from importers.mono_csv import parse_statement
                return parse_statement
            else:
                raise ValueError("Unsupported file format. Only CSV files are supported.")
        case 'privat':
            pass
        case _:
            raise ValueError(f"Unsupported source: {source}")
        