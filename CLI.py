import pyfiglet

def show_cli():
    print()
    ascii_banner = pyfiglet.figlet_format("BizFlow", font = "slant")
    print(ascii_banner)
    print('Welcome to BizFlow!')