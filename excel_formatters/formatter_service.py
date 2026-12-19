def get_excel_formatter(bank):
    if bank == 'mono':
        from excel_formatters.mono_formatter import mono_format
        return mono_format
    else:
        raise ValueError(f'Cant process fromatting for bank {bank}')