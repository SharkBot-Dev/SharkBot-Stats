module.exports = {
    apps: [{
        name: 'shark-stats',
        script: 'src/main.py',
        interpreter: '.venv/bin/python3',
        interpreter_args: '-u'
    }]
}