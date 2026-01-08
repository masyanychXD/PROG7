document.addEventListener('DOMContentLoaded', function() {
    const formContainer = document.getElementById('choice-form-container');
    const addButton = document.getElementById('add-choice');
    const totalForms = document.getElementById('id_form-TOTAL_FORMS');
    const maxForms = 10; // Максимальное количество форм
    let formCount = parseInt(totalForms.value);
    
    // Функция для обновления индексов форм
    function updateFormIndexes() {
        const forms = formContainer.querySelectorAll('.choice-form-item');
        forms.forEach((form, index) => {
            // Обновляем атрибут data-index
            form.setAttribute('data-index', index);
            
            // Обновляем name и id полей ввода
            const input = form.querySelector('input[type="text"]');
            if (input) {
                input.name = `form-${index}-choice_text`;
                input.id = `id_form-${index}-choice_text`;
            }
            
            // Обновляем кнопку удаления
            const removeBtn = form.querySelector('.remove-choice');
            if (removeBtn) {
                removeBtn.disabled = index < 2; // Первые 2 формы нельзя удалить
            }
        });
        
        // Обновляем счетчик форм
        totalForms.value = forms.length;
        formCount = forms.length;
        
        // Скрываем кнопку добавления, если достигнут лимит
        addButton.style.display = forms.length >= maxForms ? 'none' : 'block';
    }
    
    // Добавление новой формы
    addButton.addEventListener('click', function() {
        if (formCount >= maxForms) return;
        
        const template = document.querySelector('.choice-form-item').cloneNode(true);
        const newIndex = formCount;
        
        // Очищаем значение в новом поле
        const input = template.querySelector('input[type="text"]');
        input.value = '';
        input.name = `form-${newIndex}-choice_text`;
        input.id = `id_form-${newIndex}-choice_text`;
        
        // Активируем кнопку удаления для новых форм
        const removeBtn = template.querySelector('.remove-choice');
        removeBtn.disabled = false;
        
        formContainer.appendChild(template);
        updateFormIndexes();
    });
    
    // Удаление формы
    formContainer.addEventListener('click', function(e) {
        if (e.target.classList.contains('remove-choice')) {
            const formItem = e.target.closest('.choice-form-item');
            const index = parseInt(formItem.getAttribute('data-index'));
            
            // Не удаляем первые 2 формы
            if (index < 2) return;
            
            formItem.remove();
            updateFormIndexes();
        }
    });
    
    // Валидация формы
    document.getElementById('poll-form').addEventListener('submit', function(e) {
        const forms = formContainer.querySelectorAll('.choice-form-item');
        let emptyCount = 0;
        let hasContentCount = 0;
        
        forms.forEach(form => {
            const input = form.querySelector('input[type="text"]');
            if (input.value.trim() === '') {
                emptyCount++;
                input.classList.add('is-invalid');
            } else {
                hasContentCount++;
                input.classList.remove('is-invalid');
                input.classList.add('is-valid');
            }
        });
        
        // Проверяем минимальное количество заполненных форм
        if (hasContentCount < 2) {
            e.preventDefault();
            alert('Пожалуйста, заполните как минимум 2 варианта ответа!');
            return;
        }
        
        // Удаляем полностью пустые формы перед отправкой
        forms.forEach(form => {
            const input = form.querySelector('input[type="text"]');
            if (input.value.trim() === '') {
                const removeBtn = form.querySelector('.remove-choice');
                if (removeBtn && !removeBtn.disabled) {
                    form.remove();
                }
            }
        });
        
        updateFormIndexes();
    });
    
    // Инициализация
    updateFormIndexes();
});